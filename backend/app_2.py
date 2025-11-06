# app.py — Universal YOLO + EfficientNetB5 inference API (multi-format)

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image, ImageFile
import uvicorn, shutil, os
from pathlib import Path
import numpy as np
import tensorflow as tf
import keras
import logging
from PIL import ImageEnhance, ImageOps

# allow PIL to load slightly truncated files safely
ImageFile.LOAD_TRUNCATED_IMAGES = True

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
# 🔹 Paths (robust cross-platform)
# ================================
BASE_DIR   = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

# EfficientNet formats we’ll try in order of preference
EFFNET_KERAS_PATH     = MODELS_DIR / "effnet_b7_converted.keras"
EFFNET_TFLITE_PATH    = MODELS_DIR / "effnet_b7_converted.tflite"
EFFNET_SAVEDMODEL_DIR = MODELS_DIR / "DermAI_EfficientNetB7_inference"

# YOLO weights (look for the first that exists)
YOLO_PATHS = [MODELS_DIR / "best.pt", MODELS_DIR / "yolo.pt"]

# ================================
# 🔹 Load YOLO model
# ================================
yolo_ckpt = next((p for p in YOLO_PATHS if p.exists()), None)
if not yolo_ckpt:
    raise FileNotFoundError(f"❌ Could not find YOLO weights in: {YOLO_PATHS}")

yolo_model = YOLO(str(yolo_ckpt))
log.info(f"✅ YOLO model loaded: {yolo_ckpt.name}")

# ================================
# 🔹 Unified EfficientNet Loader
# ================================
class EffnetWrapper:
    """Wraps either a Keras model or a TFLite interpreter."""
    def __init__(self, keras_model=None, tflite_interpreter=None):
        self.keras_model = keras_model
        self.interpreter = tflite_interpreter
        if self.interpreter is not None:
            self.input_idx  = self.interpreter.get_input_details()[0]["index"]
            self.output_idx = self.interpreter.get_output_details()[0]["index"]

    def predict(self, x: np.ndarray) -> np.ndarray:
        if self.keras_model is not None:
            out = self.keras_model.predict(x, verbose=0)
            # ✅ Handle dict outputs gracefully
            if isinstance(out, dict):
                out = list(out.values())[0]
            return out
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

def load_effnet() -> EffnetWrapper:
    # # 1️⃣ Try .keras first
    # if EFFNET_KERAS_PATH.exists():
    #     model = tf.keras.models.load_model(str(EFFNET_KERAS_PATH), compile=False)
    #     log.info(f"✅ Loaded EfficientNetB7 (.keras) from: {EFFNET_KERAS_PATH.name}")
    #     return EffnetWrapper(keras_model=model)

    # 2️⃣ Try .tflite next
    if EFFNET_TFLITE_PATH.exists():
        interpreter = tf.lite.Interpreter(model_path=str(EFFNET_TFLITE_PATH))
        interpreter.allocate_tensors()
        log.info(f"✅ Loaded EfficientNetB5 (.tflite) from: {EFFNET_TFLITE_PATH.name}")
        return EffnetWrapper(tflite_interpreter=interpreter)

    # # 3️⃣ Fallback to SavedModel directory
    # sm_pb = EFFNET_SAVEDMODEL_DIR / "saved_model.pb"
    # if sm_pb.exists():
    #     model = keras.layers.TFSMLayer(str(EFFNET_SAVEDMODEL_DIR), call_endpoint="serving_default")
    #     log.info(f"✅ Loaded EfficientNetB5 SavedModel via TFSMLayer from: {EFFNET_SAVEDMODEL_DIR}")
    #     return EffnetWrapper(keras_model=model)

    # raise FileNotFoundError("❌ No EfficientNetB5 model found in any supported format.")

effnet = load_effnet()

# ================================
# 🔹 Class labels
# ================================
CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]

IMG_SIZE = (600, 600)  # EfficientNetB5 custom size

# ================================
# 🔹 Preprocessing & inference
# ================================
def preprocess(image: Image.Image) -> np.ndarray:
    image = image.resize(IMG_SIZE, Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)
    arr = preprocess_input(arr)
    return arr

def effnet_infer(image: Image.Image) -> np.ndarray:
    x_base = preprocess(image)
    flips = [None, 'horizontal']
    preds = []
    for f in flips:
        if f == 'horizontal':
            img_flip = np.flip(x_base, axis=2)
            preds.append(effnet.predict(img_flip))
        else:
            preds.append(effnet.predict(x_base))
    preds = np.mean(preds, axis=0)
    return preds.squeeze()


def topk_from_probs(probs: np.ndarray, k: int = 3):
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# ================================
# 🔹 FastAPI setup
# ================================
app = FastAPI(title="Skin Disease Detection API (YOLO + EfficientNetB5)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# ================================
# 🔹 Prediction Endpoint
# ================================
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    try:
        with open(img_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        img = Image.open(img_path).convert("RGB")

        # === YOLO detection ===
        results = yolo_model.predict(source=str(img_path), save=False, conf=0.25, iou=0.55, imgsz=640)
        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"})

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]

        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label = (
            yolo_model.names.get(cls_id, str(cls_id))
            if isinstance(yolo_model.names, dict)
            else str(cls_id)
        )

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = img.crop((x1, y1, x2, y2))

        # === EfficientNet classification ===
        probs = effnet_infer(crop)
        effnet_top3 = topk_from_probs(probs, k=3)

        eff_label = effnet_top3[0]["label"]
        eff_conf  = effnet_top3[0]["confidence"]

        # === Smart fusion logic (EffNet-dominant) ===
        # Entropy-based weighting: low entropy = high confidence
        eps = 1e-9
        entropy = -np.sum(probs * np.log(probs + eps))
        entropy_norm = np.clip(1 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)

        # Boost EffNet more when confident (entropy low)
        eff_weight = 0.85 + 0.1 * entropy_norm
        yolo_weight = 1.0 - eff_weight

        final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
        final_label = eff_label  # EffNet always decides the disease type

        log.info(f"Fusion → effnet={eff_label}({eff_conf:.2f}) yolo={yolo_label}({yolo_conf:.2f}) → final={final_label}({final_conf:.2f})")

        return JSONResponse(content={
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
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
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
