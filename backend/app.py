# app.py — Render-friendly, production-ready version
import os
from pathlib import Path
import shutil
import time
import logging
from functools import lru_cache
from typing import Tuple, List, Dict, Any, Optional

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageFile, ImageEnhance, ImageOps
import numpy as np
import tensorflow as tf
from tensorflow import keras

# ----------------------------------------
# ⚙️ Basic setup
# ----------------------------------------
ImageFile.LOAD_TRUNCATED_IMAGES = True
os.environ.setdefault("MPLCONFIGDIR", "/tmp/.cache/matplotlib")  # Avoid matplotlib IO issues

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("derm-ai")

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# ----------------------------------------
# 🔹 Model candidates
# ----------------------------------------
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

# ----------------------------------------
# 🔹 Utility functions
# ----------------------------------------
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# ----------------------------------------
# 🔹 EfficientNet Wrapper
# ----------------------------------------
class EffnetWrapper:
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
    # Try TFLite first
    for tflite_path in EFFNET_TFLITE_CANDIDATES:
        if tflite_path.exists():
            interpreter = tf.lite.Interpreter(model_path=str(tflite_path))
            interpreter.allocate_tensors()
            h, w = _input_hw_from_tflite(interpreter)
            log.info(f"✅ Loaded EfficientNet (TFLite): {tflite_path.name} | input={h}x{w}")
            return EffnetWrapper(tflite_interpreter=interpreter, input_size=(h, w))

    # Keras fallback
    for keras_path in EFFNET_KERAS_CANDIDATES:
        if keras_path.exists():
            model = tf.keras.models.load_model(str(keras_path), compile=False)
            ishape = model.inputs[0].shape
            h = int(ishape[1]) if ishape[1] else 400
            w = int(ishape[2]) if ishape[2] else 400
            log.info(f"✅ Loaded EfficientNet (.keras): {keras_path.name} | input={h}x{w}")
            return EffnetWrapper(keras_model=model, input_size=(h, w))

    # SavedModel fallback
    sm_pb = EFFNET_SAVEDMODEL_DIR / "saved_model.pb"
    if sm_pb.exists():
        log.info(f"✅ Loaded EfficientNet (SavedModel): {EFFNET_SAVEDMODEL_DIR}")
        model = keras.models.load_model(str(EFFNET_SAVEDMODEL_DIR))
        return EffnetWrapper(keras_model=model, input_size=(400, 400))

    raise FileNotFoundError("❌ No EfficientNet model found.")

# ----------------------------------------
# 🔹 Lazy load YOLO + Effnet
# ----------------------------------------
@lru_cache(maxsize=1)
def get_models():
    from ultralytics import YOLO
    yolo_model, effnet = None, None

    try:
        yolo_ckpt = _first_existing(YOLO_PATHS)
        if yolo_ckpt:
            yolo_model = YOLO(str(yolo_ckpt))
            log.info(f"✅ Loaded YOLO model: {yolo_ckpt.name}")
        else:
            yolo_model = YOLO("yolov8n.pt")  # fallback
            log.info("✅ Loaded fallback YOLOv8n")
    except Exception as e:
        log.exception("❌ Failed to load YOLO model")
        raise

    try:
        effnet = load_effnet()
    except Exception as e:
        log.warning(f"⚠️ EfficientNet failed to load: {e}")
        effnet = None

    return yolo_model, effnet

# ----------------------------------------
# 🔹 Labels & preprocessing
# ----------------------------------------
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
    probs = calibrate_probs(probs)
    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# ----------------------------------------
# 🌐 FastAPI app
# ----------------------------------------
app = FastAPI(title="Skin Disease Detection API")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://dermai-woad.vercel.app",
    "https://derm-ai-frontend.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "online", "message": "Skin Disease Detection API"}

@app.get("/health")
async def health_check():
    yolo_file = _first_existing(YOLO_PATHS) is not None
    effnet_file = any(p.exists() for p in EFFNET_TFLITE_CANDIDATES + EFFNET_KERAS_CANDIDATES)
    return {"status": "healthy" if yolo_file else "degraded", "models_on_disk": {"yolo": yolo_file, "efficientnet": effnet_file}, "timestamp": time.time()}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    try:
        with open(img_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        img = Image.open(img_path).convert("RGB")
        yolo_model, effnet = get_models()

        t0 = time.time()
        results = yolo_model.predict(source=str(img_path), save=False, conf=0.25, iou=0.55, imgsz=640)
        yolo_time = time.time() - t0

        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"}, status_code=400)

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label = r.names.get(cls_id, str(cls_id)).replace("_", " ").title()

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = enhance_image(img.crop((x1, y1, x2, y2)))

        effnet_section = None
        if effnet:
            t1 = time.time()
            probs = effnet_infer(crop, effnet)
            effnet_section = topk_from_probs(probs, k=3)[0]
            effnet_time = time.time() - t1
        else:
            effnet_time = 0.0

        total_time = time.time() - t0

        response = {
            "top1": {"yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)}, "effnet": effnet_section},
            "timing": {"yolo_seconds": round(yolo_time, 3), "effnet_seconds": round(effnet_time, 3), "total_seconds": round(total_time, 3)},
        }
        return JSONResponse(content=response)
    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(status_code=500, content={"error": str(e)})
    finally:
        try:
            if img_path.exists():
                os.remove(img_path)
        except Exception:
            pass

# ----------------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
