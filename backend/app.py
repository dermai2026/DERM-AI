import os
from pathlib import Path
import shutil
import io
import time
import logging
from typing import Tuple, List, Dict, Any, Optional

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageEnhance, ImageOps, ImageFile
import numpy as np
import tensorflow as tf
from tensorflow import keras

# Set matplotlib cache to tmp to avoid IO issues if using matplotlib (optional)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/.cache/matplotlib")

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

# List of model candidate paths (adjust to your actual model files)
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

# Allowed CORS origins (adjust as needed)
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://dermai-woad.vercel.app",
    "https://derm-ai-hosting.onrender.com",
]

# Utility: find first existing file in list
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# EffnetWrapper class for unified keras and tflite usage
class EffnetWrapper:
    def __init__(self, keras_model=None, tflite_interpreter=None, input_size: Tuple[int, int] = (400, 400)):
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

# Load EfficientNet model (TFLite preferred, then keras, then savedmodel)
def load_effnet() -> EffnetWrapper:
    tflite_path = _first_existing(EFFNET_TFLITE_CANDIDATES)
    if not tflite_path:
        raise FileNotFoundError("No EfficientNet TFLite model found.")
    log.info(f"Loaded EfficientNet TFLite: {tflite_path.name}")
    return EffnetWrapper(tflite_path)

    for keras_path in EFFNET_KERAS_CANDIDATES:
        if keras_path.exists():
            def _patched_tfsm_layer(**cfg):
                target_dir = str(EFFNET_SAVEDMODEL_DIR) if EFFNET_SAVEDMODEL_DIR.exists() else cfg.get("filepath", "")
                return keras.layers.TFSMLayer(target_dir, call_endpoint=cfg.get("call_endpoint", "serving_default"))
            model = tf.keras.models.load_model(
                str(keras_path), compile=False,
                custom_objects={"TFSMLayer": _patched_tfsm_layer},
            )
            try:
                ishape = model.inputs[0].shape
                h = int(ishape[1]) if ishape[1] else 400
                w = int(ishape[2]) if ishape[2] else 400
            except Exception:
                h = w = 400
            log.info(f"Loaded EfficientNet Keras: {keras_path.name} with input size {h}x{w}")
            return EffnetWrapper(keras_model=model, input_size=(h, w))

    sm_pb = EFFNET_SAVEDMODEL_DIR / "saved_model.pb"
    if sm_pb.exists():
        model = keras.layers.TFSMLayer(str(EFFNET_SAVEDMODEL_DIR), call_endpoint="serving_default")
        log.info(f"Loaded EfficientNet SavedModel at {EFFNET_SAVEDMODEL_DIR}")
        return EffnetWrapper(keras_model=model, input_size=(400, 400))

    raise FileNotFoundError("No EfficientNet model found.")

# Lazy load models with caching
# --- Lazy load EffNet ---
from functools import lru_cache
@lru_cache(maxsize=1)
def get_models():
    # from ultralytics import YOLO # REMOVE: No longer needed
    # yolo_ckpt = _first_existing(YOLO_PATHS) # REMOVE: No longer needed
    # if yolo_ckpt: # REMOVE: No longer needed
    #     yolo_model = YOLO(str(yolo_ckpt)) # REMOVE: No longer needed
    #     log.info(f"Loaded YOLO model: {yolo_ckpt.name}") # REMOVE: No longer needed
    # else: # REMOVE: No longer needed
    #     yolo_model = YOLO("yolov8n.pt") # REMOVE: No longer needed
    #     log.info("Loaded fallback YOLOv8n model") # REMOVE: No longer needed
    effnet = load_effnet()
    # return yolo_model, effnet # REMOVE: Return only effnet
    return effnet

# Preprocessing and enhancement utils
RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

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

# FastAPI app
app = FastAPI(title="Skin Disease Detection API")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://dermai-woad.vercel.app",
        "http://localhost:3000",
        "http://localhost:5173"
    ],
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
    effnet_file = any(p.exists() for p in EFFNET_TFLITE_CANDIDATES + EFFNET_KERAS_CANDIDATES)
    return {"status": "healthy" if yolo_file else "degraded", "models_on_disk": {"yolo": yolo_file, "efficientnet": effnet_file}, "timestamp": time.time()}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        img_bytes = await file.read()
        # The full image is now the input for EffNet
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB") 
        # yolo_model, effnet = get_models() # REMOVE: Get only effnet
        effnet = get_models()
        t_start = time.time()

        # REMOVE: YOLO detection logic
        # results = yolo_model.predict(source=np.array(img), save=False, conf=0.25, iou=0.55, imgsz=320)
        # if not results or len(results[0].boxes) == 0:
        #     return JSONResponse(content={"error": "No skin region detected"})
        # ... and all subsequent YOLO/cropping/fusion logic

        # Use the full, enhanced image for EffNet (the "crop" variable is no longer needed)
        enhanced_img = enhance_image(img) 

        # EfficientNet TFLite inference
        probs = effnet_infer(enhanced_img, effnet)
        effnet_top3 = topk_from_probs(probs, k=3)
        eff_label = effnet_top3[0]["label"]
        eff_conf = effnet_top3[0]["confidence"]

        # The final result is simply the EffNet result
        final_label = eff_label
        final_conf = eff_conf 

        total_time = time.time() - t_start
        return JSONResponse({
            "top1": {
                # "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)}, # REMOVE
                "effnet": effnet_top3[0],
                "fused": {"label": final_label, "confidence": final_conf}, # 'fused' now just represents the EffNet result
            },
            "top2": effnet_top3[1] if len(effnet_top3) > 1 else None,
            "top3": effnet_top3[2] if len(effnet_top3) > 2 else None,
            "timing": {"total_seconds": round(total_time, 3)}
        })

    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
