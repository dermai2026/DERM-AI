import os
from pathlib import Path
import shutil
import time
import logging
from typing import Tuple, List, Dict, Any, Optional

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageEnhance, ImageOps, ImageFile
import numpy as np

# Import EfficientNet preprocessing
import tensorflow as tf
from tensorflow.keras.applications.efficientnet import preprocess_input

# Optional Supabase logging
from supabase_config import log_prediction_result

# Set matplotlib cache to tmp to avoid IO issues
os.environ.setdefault("MPLCONFIGDIR", "/tmp/.cache/matplotlib")

# Prediction thresholds
YOLO_CONFIDENCE_THRESHOLD = 0.10
EFFNET_MIN_CONFIDENCE = 0.90
BCC_CONFIDENCE_THRESHOLD = 0.60

# Logging setup
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("skin-ai")

# Directories
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Allow truncated images
ImageFile.LOAD_TRUNCATED_IMAGES = True

# Model candidate paths
EFFNET_TFLITE_CANDIDATES = [
    MODELS_DIR / "effnet_b5_new.tflite",
    MODELS_DIR / "effnet_b7_converted.tflite",
    MODELS_DIR / "effnet_b5.tflite",
]

YOLO_PATHS = [
    MODELS_DIR / "best.pt",
    MODELS_DIR / "model_yolo.pt",
    MODELS_DIR / "yolo.pt",
]

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://dermai-woad.vercel.app",
    "https://dermai-api-1026496564603.asia-southeast1.run.app"
]

# =========================
# Utils
# =========================
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# =========================
# YOLO
# =========================
from functools import lru_cache
@lru_cache(maxsize=1)
def get_yolo_model():
    from ultralytics import YOLO
    yolo_ckpt = _first_existing(YOLO_PATHS)
    if yolo_ckpt:
        model = YOLO(str(yolo_ckpt))
        log.info(f"✅ Loaded YOLO model: {yolo_ckpt.name}")
        return model
    else:
        log.warning("No YOLO checkpoint found, using fallback yolov8n.pt")
        model = YOLO("yolov8n.pt")
        log.info("✅ Loaded fallback YOLOv8n model")
        return model

# =========================
# EfficientNet
# =========================
class EffnetWrapper:
    """Wrap TFLite EfficientNet"""
    def __init__(self, interpreter: tf.lite.Interpreter):
        self.interpreter = interpreter
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.input_idx = self.input_details[0]["index"]
        self.output_idx = self.output_details[0]["index"]
        ishape = self.input_details[0]["shape"]
        self.input_size = (int(ishape[1]), int(ishape[2])) if len(ishape) == 4 else (400, 400)

    def predict(self, x: np.ndarray) -> np.ndarray:
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

@lru_cache(maxsize=1)
def get_effnet_model() -> Optional[EffnetWrapper]:
    try:
        for tflite_path in EFFNET_TFLITE_CANDIDATES:
            if tflite_path.exists():
                wrapper = EffnetWrapper(tf.lite.Interpreter(model_path=str(tflite_path)))
                log.info(f"✅ Loaded EfficientNet TFLite: {tflite_path.name} | input={wrapper.input_size}")
                return wrapper
        log.warning("⚠️ No EfficientNet TFLite model found")
        return None
    except Exception as e:
        log.warning(f"⚠️ Failed to load EfficientNet: {e}")
        return None

# =========================
# Labels & preprocessing
# =========================
RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

def enhance_image(image: Image.Image) -> Image.Image:
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image

def preprocess_image(image: Image.Image, size: Tuple[int, int]) -> np.ndarray:
    h, w = size
    image = image.resize((w, h), Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)
    return preprocess_input(arr)

def calibrate_probs(probs: np.ndarray, temperature: float = 0.9) -> np.ndarray:
    probs = np.exp(np.log(probs + 1e-9) / temperature)
    return probs / np.sum(probs)

def effnet_predict(image: Image.Image, model: EffnetWrapper) -> np.ndarray:
    x_base = preprocess_image(image, model.input_size)
    preds = []

    # Simple TTA
    variants = [
        x_base,
        np.flip(x_base, axis=2),
        np.flip(x_base, axis=1),
        np.rot90(x_base, 1, (1, 2)),
    ]
    for aug in variants:
        preds.append(model.predict(aug))

    probs = np.mean(preds, axis=0).squeeze()
    probs = calibrate_probs(probs, temperature=0.9)

    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# =========================
# FastAPI
# =========================
app = FastAPI(title="Skin Disease Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "online", "message": "Skin Disease Detection API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    yolo_loaded = get_yolo_model() is not None
    effnet_loaded = get_effnet_model() is not None
    return {
        "status": "healthy" if yolo_loaded else "degraded",
        "models_loaded": {"yolo": yolo_loaded, "efficientnet": effnet_loaded},
        "timestamp": time.time()
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    try:
        with open(img_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        img = Image.open(img_path).convert("RGB")

        # Load models
        yolo_model = get_yolo_model()
        effnet_model = get_effnet_model()

        t_start = time.time()

        # YOLO detection (lowered conf threshold)
        results = yolo_model.predict(
            source=str(img_path),
            save=False,
            conf=0.10,   # Lowered to catch weak detections
            iou=0.55,
            imgsz=640,
            verbose=False
        )

        # Handle no detection gracefully
        if not results or len(results[0].boxes) == 0:
            return JSONResponse({
                "success": False,
                "message": "No skin region detected. Please use a clearer or closer image.",
                "top1": None
            }, status_code=200)

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label = yolo_model.names.get(cls_id, str(cls_id)).replace("_", " ").title()

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = enhance_image(img.crop((x1, y1, x2, y2)))

        # EfficientNet
        effnet_result = None
        final_label = yolo_label
        final_conf = float(np.round(yolo_conf, 3))
        top2 = top3 = None
        effnet_time = 0.0

        if effnet_model is not None:
            t0 = time.time()
            probs = effnet_predict(crop, effnet_model)
            effnet_time = time.time() - t0

            eps = 1e-9
            entropy = -np.sum(probs * np.log(probs + eps))
            entropy_norm = np.clip(1 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)

            effnet_top3 = topk_from_probs(probs, k=3)
            effnet_result = effnet_top3[0]

            if entropy_norm < 0.25:
                weighted = np.zeros_like(probs)
                weights = np.array([1.0, 0.7, 0.5])
                idx = probs.argsort()[-3:][::-1]
                for w, i in zip(weights, idx):
                    weighted[i] += probs[i] * w
                probs = weighted / weighted.sum()
                effnet_top3 = topk_from_probs(probs, k=3)
                effnet_result = effnet_top3[0]
                log.info("⚠️ High entropy — applied top-3 weighted fallback")

            # Fusion
            eff_label = effnet_top3[0]["label"]
            eff_conf = effnet_top3[0]["confidence"]
            eff_weight = 0.75 + 0.15 * entropy_norm
            yolo_weight = 1.0 - eff_weight
            final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
            final_label = eff_label
            top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
            top3 = effnet_top3[2] if len(effnet_top3) > 2 else None

        total_time = time.time() - t_start

        log.info(f"✅ Prediction: {final_label} ({final_conf:.2f}) | "
                 f"YOLO: {yolo_conf:.3f}, EffNet: {effnet_time:.3f}, Total: {total_time:.3f}")

        return JSONResponse({
            "success": True,
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
                "effnet": effnet_result,
                "fused": {"label": final_label, "confidence": final_conf}
            },
            "top2": top2,
            "top3": top3,
            "timing": {
                "yolo_seconds": round(yolo_conf, 3),
                "effnet_seconds": round(effnet_time, 3),
                "total_seconds": round(total_time, 3)
            }
        })

    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(status_code=500, content={
            "success": False,
            "message": f"Internal server error: {str(e)}"
        })
    finally:
        try:
            if img_path.exists():
                os.remove(img_path)
        except Exception:
            pass

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
