# app.py — YOLO + EfficientNetB5 API with BCC-aware inference and entropy fallback

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image, ImageFile, ImageEnhance, ImageOps
import uvicorn, shutil, os
from pathlib import Path
import numpy as np
import tensorflow as tf
import keras
import logging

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
# 🔹 Paths
# ================================
BASE_DIR   = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

EFFNET_TFLITE_PATH = MODELS_DIR / "effnet_b7_converted.tflite"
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
# 🔹 EfficientNet Wrapper
# ================================
class EffnetWrapper:
    def __init__(self, keras_model=None, tflite_interpreter=None):
        self.keras_model = keras_model
        self.interpreter = tflite_interpreter
        if self.interpreter is not None:
            self.input_idx  = self.interpreter.get_input_details()[0]["index"]
            self.output_idx = self.interpreter.get_output_details()[0]["index"]

    def predict(self, x: np.ndarray) -> np.ndarray:
        if self.keras_model is not None:
            out = self.keras_model.predict(x, verbose=0)
            if isinstance(out, dict):
                out = list(out.values())[0]
            return out
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

def load_effnet() -> EffnetWrapper:
    if EFFNET_TFLITE_PATH.exists():
        interpreter = tf.lite.Interpreter(model_path=str(EFFNET_TFLITE_PATH))
        interpreter.allocate_tensors()
        log.info(f"✅ Loaded EfficientNetB5 (.tflite) from: {EFFNET_TFLITE_PATH.name}")
        return EffnetWrapper(tflite_interpreter=interpreter)
    raise FileNotFoundError("❌ No EfficientNet model found.")

effnet = load_effnet()

# ================================
# 🔹 Class labels
# ================================
CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]

IMG_SIZE = (600, 600)

# ================================
# 🔹 Label formatting helper
# ================================
def format_label(label: str) -> str:
    """Convert 'basal_cell_carcinoma' -> 'Basal Cell Carcinoma'"""
    return label.replace("_", " ").title()

# ================================
# 🔹 Image preprocessing
# ================================
def enhance_image(image: Image.Image) -> Image.Image:
    """Contrast/sharpness boost to reveal subtle BCC texture."""
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image

def preprocess(image: Image.Image) -> np.ndarray:
    image = image.resize(IMG_SIZE, Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)
    arr = preprocess_input(arr)
    return arr

# ================================
# 🔹 EfficientNet inference
# ================================
def effnet_infer(image: Image.Image) -> np.ndarray:
    x_base = preprocess(image)
    flips = [None, 'horizontal']
    preds = []
    for f in flips:
        if f == 'horizontal':
            preds.append(effnet.predict(np.flip(x_base, axis=2)))
        else:
            preds.append(effnet.predict(x_base))
    probs = np.mean(preds, axis=0).squeeze()

    # 🔸 Adaptive BCC boost
    bcc_idx = CLASS_NAMES.index("basal_cell_carcinoma")
    if 0.05 < probs[bcc_idx] < 0.20:
        probs[bcc_idx] *= 1.3
        probs /= probs.sum()

    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3):
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": format_label(CLASS_NAMES[i]), "confidence": float(np.round(probs[i], 3))} for i in idx]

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
        yolo_label = format_label(yolo_label)

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = img.crop((x1, y1, x2, y2))
        crop = enhance_image(crop)

        # === EfficientNet inference ===
        probs = effnet_infer(crop)
        eps = 1e-9
        entropy = -np.sum(probs * np.log(probs + eps))
        entropy_norm = np.clip(1 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)

        effnet_top3 = topk_from_probs(probs, k=3)

        # 🔸 Entropy-based fallback
        if entropy_norm < 0.2:  # High uncertainty
            weighted_probs = np.zeros_like(probs)
            weights = np.array([1.0, 0.7, 0.5])
            idx = probs.argsort()[-3:][::-1]
            for w, i in zip(weights, idx):
                weighted_probs[i] += probs[i] * w
            probs = weighted_probs / weighted_probs.sum()
            effnet_top3 = topk_from_probs(probs, k=3)
            log.info("⚠️ Entropy high — applied top-3 weighted averaging fallback")

        eff_label = effnet_top3[0]["label"]
        eff_conf  = effnet_top3[0]["confidence"]

        # === Fusion (EffNet-dominant) ===
        eff_weight = 0.85 + 0.1 * entropy_norm
        yolo_weight = 1.0 - eff_weight

        final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
        final_label = format_label(eff_label)

        log.info(
            f"Fusion → effnet={eff_label}({eff_conf:.2f}) "
            f"yolo={yolo_label}({yolo_conf:.2f}) "
            f"→ final={final_label}({final_conf:.2f})"
        )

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
