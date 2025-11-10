# app.py — Render-friendly, lazy-loading, health-safe version
import os
# ensure matplotlib writes cache to tmp (avoids extra IO issues)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/.cache/matplotlib")

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageFile, ImageEnhance, ImageOps
import uvicorn, shutil, os as _os
from pathlib import Path
import numpy as np
import tensorflow as tf
import keras
import logging
from typing import Tuple, List, Dict, Any, Optional
import time
from functools import lru_cache

# =====================================
# ⚙️ Basic Setup
# =====================================
ImageFile.LOAD_TRUNCATED_IMAGES = True
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("derm-ai")

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# =====================================
# 🔹 Model Paths
# =====================================
EFFNET_TFLITE_CANDIDATES = [
    MODELS_DIR / "effnet_b5_new.tflite",
    MODELS_DIR / "effnet_b7_converted.tflite",
    MODELS_DIR / "effnet_b5.tflite",
]

EFFNET_KERAS_CANDIDATES = [
    MODELS_DIR / "effnet_b5_new.keras",
    MODELS_DIR / "effnet_b7_converted.keras",
]

EFFNET_SAVEDMODEL_DIR = MODELS_DIR / "DermAI_EfficientNetB5_inference"

YOLO_PATHS = [
    MODELS_DIR / "best.pt",
    MODELS_DIR / "model_yolo.pt",
    MODELS_DIR / "yolo.pt",
]

# =====================================
# 🔹 Utils
# =====================================
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# =====================================
# 🔹 EfficientNet Wrapper
# =====================================
class EffnetWrapper:
    """Unified interface for Keras and TFLite models."""
    def __init__(self, keras_model=None, tflite_interpreter=None, input_size: Tuple[int, int]=(400, 400)):
        self.keras_model = keras_model
        self.interpreter = tflite_interpreter
        self.input_size = input_size

        if self.interpreter is not None:
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            self.input_idx = self.input_details[0]["index"]
            self.output_idx = self.output_details[0]["index"]

    def predict(self, x: np.ndarray) -> np.ndarray:
        if self.keras_model is not None:
            out = self.keras_model.predict(x, verbose=0)
            if isinstance(out, dict):
                out = list(out.values())[0]
            return out
        # TFLite path
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

def _input_hw_from_tflite(interpreter) -> Tuple[int, int]:
    ishape = interpreter.get_input_details()[0]["shape"]
    if len(ishape) == 4:
        return int(ishape[1]), int(ishape[2])
    return 400, 400

def load_effnet() -> EffnetWrapper:
    """
    Try to load EfficientNet preferring TFLite (lowest RAM).
    May raise exceptions (caller will handle).
    """
    # TFLite first (smaller RAM footprint generally)
    for tflite_path in EFFNET_TFLITE_CANDIDATES:
        if tflite_path.exists():
            # allocate_tensors() can be memory-heavy
            interpreter = tf.lite.Interpreter(model_path=str(tflite_path))
            interpreter.allocate_tensors()
            h, w = _input_hw_from_tflite(interpreter)
            log.info(f"✅ Loaded EfficientNet (TFLite): {tflite_path.name} | input={h}x{w}")
            return EffnetWrapper(tflite_interpreter=interpreter, input_size=(h, w))

    # Keras fallback
    for keras_path in EFFNET_KERAS_CANDIDATES:
        if keras_path.exists():
            def _patched_tfsm_layer(**cfg):
                target_dir = str(EFFNET_SAVEDMODEL_DIR) if EFFNET_SAVEDMODEL_DIR.exists() else cfg.get("filepath", "")
                return keras.layers.TFSMLayer(target_dir, call_endpoint=cfg.get("call_endpoint", "serving_default"))

            model = tf.keras.models.load_model(
                str(keras_path),
                compile=False,
                custom_objects={"TFSMLayer": _patched_tfsm_layer},
            )
            try:
                ishape = model.inputs[0].shape
                h = int(ishape[1]) if ishape[1] else 400
                w = int(ishape[2]) if ishape[2] else 400
            except Exception:
                h = w = 400
            log.info(f"✅ Loaded EfficientNet (.keras): {keras_path.name} | input={h}x{w}")
            return EffnetWrapper(keras_model=model, input_size=(h, w))

    # SavedModel fallback
    sm_pb = EFFNET_SAVEDMODEL_DIR / "saved_model.pb"
    if sm_pb.exists():
        model = keras.layers.TFSMLayer(str(EFFNET_SAVEDMODEL_DIR), call_endpoint="serving_default")
        log.info(f"✅ Loaded EfficientNet (SavedModel): {EFFNET_SAVEDMODEL_DIR}")
        return EffnetWrapper(keras_model=model, input_size=(400, 400))

    raise FileNotFoundError("❌ No EfficientNet model found.")

# =====================================
# 💤 Lazy Load Models with YOLOv8n Fallback
# =====================================
@lru_cache(maxsize=1)
def get_models():
    """
    Returns (yolo_model, effnet_or_None).
    Only called from /predict (health endpoint no longer calls this).
    """
    from ultralytics import YOLO
    yolo_model = None
    effnet = None

    # try to load a user checkpoint first; if it fails, fall back to built-in lightweight model
    try:
        yolo_ckpt = _first_existing(YOLO_PATHS)
        if yolo_ckpt:
            yolo_model = YOLO(str(yolo_ckpt))
            log.info(f"✅ Loaded YOLO model: {yolo_ckpt.name}")
        else:
            raise FileNotFoundError("No YOLO file found in models folder.")
    except Exception as e:
        log.warning(f"⚠️ Failed to load YOLO custom checkpoint ({e}), falling back to yolov8n.pt")
        try:
            yolo_model = YOLO("yolov8n.pt")
            log.info("✅ Loaded fallback built-in yolov8n.pt")
        except Exception as inner:
            log.exception("❌ Failed to load fallback yolov8n.pt")
            raise

    # Effnet: try loading; on failure we return None (so we don't crash with OOM)
    try:
        effnet = load_effnet()
    except Exception as e:
        # Log the failure but allow the service to continue with YOLO-only operation
        log.exception(f"⚠️ EfficientNet failed to load (continuing without it): {e}")
        effnet = None

    return yolo_model, effnet

# =====================================
# 🔹 Labels & preprocessing
# =====================================
RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

try:
    from tensorflow.keras.applications.efficientnet import preprocess_input
except Exception:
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
    preds = []
    variants = [
        x_base,
        np.flip(x_base, axis=2),
        np.flip(x_base, axis=1),
        np.rot90(x_base, 1, (1, 2)),
    ]
    for aug in variants:
        preds.append(effnet.predict(aug))

    probs = np.mean(preds, axis=0).squeeze()
    probs = calibrate_probs(probs, temperature=0.9)

    bcc_idx = CLASS_NAMES.index("Basal Cell Carcinoma")
    if 0.05 < probs[bcc_idx] < 0.20:
        probs[bcc_idx] *= 1.25
        probs /= probs.sum()

    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# =====================================
# 🌐 FastAPI App
# =====================================
app = FastAPI(title="Skin Disease Detection API (YOLO + EfficientNet)")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "derm-lzqzjhuz5-ernests-projects-68bbd7e6.vercel.app",
    "https://derm-ai-frontend.vercel.app",
    "https://dermai-woad.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================
# 🔹 Health Check (no model loading here)
# =====================================
@app.get("/")
async def root():
    return {"status": "online", "message": "Skin Disease Detection API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """
    NOTE: This endpoint intentionally does NOT load models.
    It only checks whether model files exist on disk to avoid probing-triggered OOM.
    """
    yolo_file = _first_existing(YOLO_PATHS) is not None
    effnet_file = any(p.exists() for p in EFFNET_TFLITE_CANDIDATES + EFFNET_KERAS_CANDIDATES)
    return {
        "status": "healthy" if yolo_file else "degraded",
        "models_on_disk": {"yolo": yolo_file, "efficientnet_available": effnet_file},
        "timestamp": time.time()
    }

# =====================================
# 🔹 Prediction Endpoint
# =====================================
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    try:
        with open(img_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        img = Image.open(img_path).convert("RGB")

        # load models (lazy) — only triggered by actual predict requests
        yolo_model, effnet = get_models()

        t_start_total = time.time()
        t0 = time.time()
        results = yolo_model.predict(source=str(img_path), save=False, conf=0.25, iou=0.55, imgsz=640)
        yolo_time = time.time() - t0

        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"})

        r = results[0]
        # pick best box by confidence
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label_raw = yolo_model.names.get(cls_id, str(cls_id)) if isinstance(yolo_model.names, dict) else str(cls_id)
        yolo_label = yolo_label_raw.replace("_", " ").title()

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = img.crop((x1, y1, x2, y2))
        crop = enhance_image(crop)

        # EfficientNet inference if available; otherwise return YOLO-only result
        effnet_time = 0.0
        if effnet is not None:
            t1 = time.time()
            probs = effnet_infer(crop, effnet)
            effnet_time = time.time() - t1

            eps = 1e-9
            entropy = -np.sum(probs * np.log(probs + eps))
            entropy_norm = np.clip(1 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)
            effnet_top3 = topk_from_probs(probs, k=3)

            if entropy_norm < 0.25:
                weighted = np.zeros_like(probs)
                weights = np.array([1.0, 0.7, 0.5])
                idx = probs.argsort()[-3:][::-1]
                for w, i in zip(weights, idx):
                    weighted[i] += probs[i] * w
                probs = weighted / weighted.sum()
                effnet_top3 = topk_from_probs(probs, k=3)
                log.info("⚠️ Entropy high — applied top-3 weighted fallback")

            eff_label = effnet_top3[0]["label"]
            eff_conf = effnet_top3[0]["confidence"]

            eff_weight = 0.75 + 0.15 * entropy_norm
            yolo_weight = 1.0 - eff_weight
            final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
            final_label = eff_label

            top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
            top3 = effnet_top3[2] if len(effnet_top3) > 2 else None
            effnet_section = effnet_top3[0]
        else:
            # If Effnet not available, return YOLO-only result and mention effnet missing
            final_label = yolo_label
            final_conf = float(np.round(yolo_conf, 3))
            top2 = None
            top3 = None
            effnet_section = None
            log.warning("⚠️ EfficientNet model not loaded; returning YOLO-only results")

        total_time = time.time() - t_start_total

        log.info(f"Fusion → final={final_label}({final_conf:.2f}) | time: yolo={yolo_time:.3f}s, effnet={effnet_time:.3f}s, total={total_time:.3f}s")

        return JSONResponse(content={
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
                "effnet": effnet_section,
                "fused": {"label": final_label, "confidence": final_conf},
            },
            "top2": top2,
            "top3": top3,
            "timing": {"yolo_seconds": round(yolo_time, 3), "effnet_seconds": round(effnet_time, 3), "total_seconds": round(total_time, 3)},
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

# =====================================
# 🔹 Run server
# =====================================
if __name__ == "__main__":
    port = int(_os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
