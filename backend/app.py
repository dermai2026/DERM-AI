from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image
import uvicorn, shutil, os
from pathlib import Path
import numpy as np
import tensorflow as tf
import logging

# Try safe import for preprocess_input
try:
    from tensorflow.keras.applications.efficientnet import preprocess_input
except ImportError:
    from keras.applications.efficientnet import preprocess_input

# ================================
# 🔧 Logging
# ================================
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("derm-ai")

# ================================
# 🔹 Load YOLO model (PyTorch)
# ================================
YOLO_MODEL_PATH = "models/model_yolo.pt"
yolo_model = YOLO(YOLO_MODEL_PATH)

# ================================
# 🔹 Load EfficientNet TFLite model
# ================================
EFFNET_MODEL_PATH = "models/effnet_b5.tflite"

# Original exported classes
TFLITE_CLASSES = [
    "acne",
    "atopic dermatitis",
    "melanoma",
    "psoriasis",
    "scabies",
    "unknown",
    "normal"
]

# Mapping: rename / drop
CLASS_MAPPING = {
    "melanoma": "moles",
}

# Final usable classes
CLASS_NAMES = [CLASS_MAPPING.get(c, c) for c in TFLITE_CLASSES if CLASS_MAPPING.get(c, c) is not None]

# Load TFLite interpreter
interpreter = tf.lite.Interpreter(model_path=EFFNET_MODEL_PATH)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Input shape
in_shape = list(input_details[0]["shape"])
if len(in_shape) == 3:
    H, W, C = in_shape
else:
    _, H, W, C = in_shape

# ================================
# 🔹 Preprocessing
# ================================
def preprocess(image: Image.Image) -> np.ndarray:
    """Resize and preprocess image to match EfficientNet training."""
    image = image.resize((W, H))
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)  # (1,H,W,C)
    arr = preprocess_input(arr)        # ✅ same as training
    return arr

def tflite_infer(image: Image.Image) -> np.ndarray:
    """Run TFLite inference with class remapping."""
    x = preprocess(image)
    interpreter.set_tensor(input_details[0]["index"], x)
    interpreter.invoke()
    raw = interpreter.get_tensor(output_details[0]["index"]).squeeze()

    # Ensure softmax probabilities
    if not (np.all(raw >= 0.0) and np.all(raw <= 1.0) and 0.98 <= raw.sum() <= 1.02):
        raw = np.exp(raw - np.max(raw))
        raw = raw / np.sum(raw)

    # Apply class mapping (drop scabies)
    filtered_probs = []
    for cls, prob in zip(TFLITE_CLASSES, raw):
        mapped = CLASS_MAPPING.get(cls, cls)
        if mapped is None:
            continue
        filtered_probs.append(prob)

    return np.array(filtered_probs, dtype=np.float32)

def topk_from_probs(probs: np.ndarray, k: int = 3):
    """Return top-k predictions with remapped class names."""
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# ================================
# 🔹 FastAPI setup
# ================================
app = FastAPI(title="Skin Disease Detection API (YOLO + TFLite EffNet)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # adjust for your Vue frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# ================================
# 🔹 Prediction Endpoint
# ================================
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    try:
        # Save incoming file (from camera snapshot or upload)
        with open(img_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        img = Image.open(img_path).convert("RGB")

        # YOLO detection
        results = yolo_model.predict(source=str(img_path), save=False, conf=0.25)
        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"})

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]

        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label = yolo_model.names.get(cls_id, str(cls_id)) if isinstance(yolo_model.names, dict) else str(cls_id)

        bbox = box.xyxy[0].tolist()
        x1, y1, x2, y2 = map(int, bbox)
        crop = img.crop((x1, y1, x2, y2))

        # EffNet classification
        probs = tflite_infer(crop)
        effnet_top3 = topk_from_probs(probs, k=3)

        # Fusion
        eff_label = effnet_top3[0]["label"]
        eff_conf = effnet_top3[0]["confidence"]
        final_conf = float(np.round(0.3 * yolo_conf + 0.7 * eff_conf, 3))
        final_label = eff_label if eff_conf >= yolo_conf else yolo_label

        return JSONResponse(content={
            "top1": {
                "yolo": {"label": yolo_label, "confidence": float(np.round(yolo_conf, 3))},
                "effnet": effnet_top3[0],
                "fused": {"label": final_label, "confidence": final_conf}
            },
            "top2": effnet_top3[1] if len(effnet_top3) > 1 else None,
            "top3": effnet_top3[2] if len(effnet_top3) > 2 else None
        })

    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(status_code=500, content={"error": str(e)})

    finally:
        try:
            if img_path.exists():
                os.remove(img_path)
        except Exception:
            pass

# ================================
# 🔹 Run server
# ================================
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
