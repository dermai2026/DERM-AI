import os
from pathlib import Path
import time
import logging
from typing import Tuple, List, Dict, Any, Optional
from io import BytesIO
import gc

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageEnhance, ImageOps, ImageFile
import numpy as np
import tensorflow as tf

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

# Model paths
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

# Utility functions
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# Effnet TFLite wrapper
class EffnetWrapper:
    def __init__(self, tflite_interpreter, input_size: Tuple[int, int] = (224, 224)):
        self.interpreter = tflite_interpreter
        self.input_size = input_size
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.input_idx = self.input_details[0]["index"]
        self.output_idx = self.output_details[0]["index"]

    def predict(self, x: np.ndarray) -> np.ndarray:
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

def _input_hw_from_tflite(interpreter) -> Tuple[int, int]:
    shape = interpreter.get_input_details()[0]["shape"]
    return int(shape[1]), int(shape[2]) if len(shape) == 4 else (224, 224)

def load_effnet() -> EffnetWrapper:
    for tflite_path in EFFNET_TFLITE_CANDIDATES:
        if tflite_path.exists():
            interpreter = tf.lite.Interpreter(model_path=str(tflite_path))
            interpreter.allocate_tensors()
            h, w = _input_hw_from_tflite(interpreter)
            log.info(f"Loaded EfficientNet TFLite: {tflite_path.name} ({h}x{w})")
            return EffnetWrapper(interpreter, input_size=(h, w))
    log.warning("No TFLite EfficientNet found; skipping EfficientNet")
    return None

# Lazy model loading
from functools import lru_cache
@lru_cache(maxsize=1)
def get_models():
    from ultralytics import YOLO
    # Load YOLO
    yolo_model = None
    effnet = None
    yolo_ckpt = _first_existing(YOLO_PATHS)
    try:
        if yolo_ckpt:
            yolo_model = YOLO(str(yolo_ckpt))
        else:
            yolo_model = YOLO("yolov8n.pt")
        log.info(f"Loaded YOLO model: {yolo_ckpt.name if yolo_ckpt else 'yolov8n.pt'}")
    except Exception as e:
        log.error(f"Failed to load YOLO: {e}")
    # Load EfficientNet
    effnet = load_effnet()
    return yolo_model, effnet

# Class names
RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

# Preprocessing
try:
    from tensorflow.keras.applications.efficientnet import preprocess_input
except ImportError:
    from keras.applications.efficientnet import preprocess_input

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

def effnet_infer(image: Image.Image, effnet: EffnetWrapper) -> np.ndarray:
    x_base = preprocess_image(image, effnet.input_size)
    probs = effnet.predict(x_base).squeeze()
    probs = calibrate_probs(probs)
    # Slight BCC adjustment
    bcc_idx = CLASS_NAMES.index("Basal Cell Carcinoma")
    if 0.05 < probs[bcc_idx] < 0.20:
        probs[bcc_idx] *= 1.25
        probs /= probs.sum()
    del x_base
    gc.collect()
    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# FastAPI app
app = FastAPI(title="Skin Disease Detection API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "online", "message": "Skin Disease Detection API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    yolo_file = _first_existing(YOLO_PATHS) is not None
    effnet_file = any(p.exists() for p in EFFNET_TFLITE_CANDIDATES)
    return {
        "status": "healthy" if yolo_file else "degraded",
        "models_on_disk": {"yolo": yolo_file, "efficientnet": effnet_file},
        "timestamp": time.time()
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        content = await file.read()
        img = Image.open(BytesIO(content)).convert("RGB")
        yolo_model, effnet = get_models()
        t_start_total = time.time()

        # YOLO detection
        t0 = time.time()
        results = yolo_model.predict(source=np.array(img), save=False, conf=0.25, iou=0.55, imgsz=320)
        yolo_time = time.time() - t0

        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"})

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label_raw = yolo_model.names.get(cls_id, str(cls_id)) if isinstance(yolo_model.names, dict) else str(cls_id)
        yolo_label = yolo_label_raw.replace("_", " ").title()

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = img.crop((x1, y1, x2, y2))
        crop = enhance_image(crop)

        effnet_time = 0.0
        if effnet:
            t1 = time.time()
            probs = effnet_infer(crop, effnet)
            effnet_time = time.time() - t1
            effnet_top3 = topk_from_probs(probs, k=3)

            eff_label = effnet_top3[0]["label"]
            eff_conf = effnet_top3[0]["confidence"]
            eff_weight = 0.75
            yolo_weight = 1.0 - eff_weight
            final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
            final_label = eff_label

            top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
            top3 = effnet_top3[2] if len(effnet_top3) > 2 else None
        else:
            final_label = yolo_label
            final_conf = float(np.round(yolo_conf, 3))
            top2 = top3 = None

        total_time = time.time() - t_start_total
        log.info(f"Prediction done: {final_label}({final_conf:.2f}) | YOLO: {yolo_time:.3f}s, EffNet: {effnet_time:.3f}s, Total: {total_time:.3f}s")

        del img, crop
        gc.collect()

        return JSONResponse(content={
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
                "effnet": effnet_top3[0] if effnet else None,
                "fused": {"label": final_label, "confidence": final_conf},
            },
            "top2": top2,
            "top3": top3,
            "timing": {"yolo_seconds": round(yolo_time, 3), "effnet_seconds": round(effnet_time, 3), "total_seconds": round(total_time, 3)},
        })

    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port, workers=1)
