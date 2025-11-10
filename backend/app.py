import io
import time
import logging
from pathlib import Path
from typing import Tuple, List, Optional, Dict, Any

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageEnhance, ImageOps, ImageFile
import numpy as np
import tensorflow as tf

# Logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("skin-ai")

# Paths
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
ImageFile.LOAD_TRUNCATED_IMAGES = True

EFFNET_TFLITE_CANDIDATES = [
    MODELS_DIR / "effnet_b5_new.tflite",
    MODELS_DIR / "effnet_b5.tflite",
]

YOLO_PATHS = [
    MODELS_DIR / "best.pt",
    MODELS_DIR / "yolo.pt",
]

RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

# --- Utility ---
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# --- EfficientNet TFLite wrapper ---
class EffnetWrapper:
    def __init__(self, tflite_path: Path, input_size: Tuple[int, int] = (224, 224)):
        self.interpreter = tf.lite.Interpreter(model_path=str(tflite_path))
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.input_idx = self.input_details[0]["index"]
        self.output_idx = self.output_details[0]["index"]
        self.input_size = input_size

    def predict(self, x: np.ndarray) -> np.ndarray:
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx).squeeze()

def load_effnet() -> EffnetWrapper:
    tflite_path = _first_existing(EFFNET_TFLITE_CANDIDATES)
    if not tflite_path:
        raise FileNotFoundError("No EfficientNet TFLite model found.")
    log.info(f"Loaded EfficientNet TFLite: {tflite_path.name}")
    return EffnetWrapper(tflite_path)

# --- Lazy load YOLO + EffNet ---
from functools import lru_cache
@lru_cache(maxsize=1)
def get_models():
    from ultralytics import YOLO
    yolo_ckpt = _first_existing(YOLO_PATHS)
    if yolo_ckpt:
        yolo_model = YOLO(str(yolo_ckpt))
        log.info(f"Loaded YOLO model: {yolo_ckpt.name}")
    else:
        yolo_model = YOLO("yolov8n.pt")
        log.info("Loaded fallback YOLOv8n model")
    effnet = load_effnet()
    return yolo_model, effnet

# --- Preprocessing ---
try:
    from tensorflow.keras.applications.efficientnet import preprocess_input
except ImportError:
    from keras.applications.efficientnet import preprocess_input

def enhance_image(image: Image.Image) -> Image.Image:
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.2)
    image = ImageEnhance.Sharpness(image).enhance(1.1)
    return image

def preprocess_image(image: Image.Image, size: Tuple[int, int]) -> np.ndarray:
    h, w = size
    image = image.resize((w, h), Image.LANCZOS)
    arr = np.expand_dims(np.array(image).astype(np.float32), axis=0)
    return preprocess_input(arr)

def effnet_infer(image: Image.Image, effnet: EffnetWrapper) -> np.ndarray:
    x = preprocess_image(image, effnet.input_size)
    probs = effnet.predict(x)
    probs = np.exp(np.log(probs + 1e-9) / 0.9)
    return probs / np.sum(probs)

def topk_from_probs(probs: np.ndarray, k: int = 3) -> list:
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# --- FastAPI ---
app = FastAPI(title="Skin Disease Detection API (TFLite Optimized)")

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

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        img_bytes = await file.read()
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        yolo_model, effnet = get_models()
        t_start = time.time()

        # YOLO detection (small image size)
        results = yolo_model.predict(source=np.array(img), save=False, conf=0.25, iou=0.55, imgsz=320)
        if not results or len(results[0].boxes) == 0:
            return JSONResponse(content={"error": "No skin region detected"})

        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        yolo_label = yolo_model.names.get(cls_id, str(cls_id)).replace("_", " ").title()

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = enhance_image(img.crop((x1, y1, x2, y2)))

        # EfficientNet TFLite inference
        probs = effnet_infer(crop, effnet)
        effnet_top3 = topk_from_probs(probs, k=3)
        eff_label = effnet_top3[0]["label"]
        eff_conf = effnet_top3[0]["confidence"]

        # Simple fusion
        eff_weight = 0.75
        final_conf = float(np.round(eff_weight * eff_conf + (1 - eff_weight) * yolo_conf, 3))
        final_label = eff_label

        total_time = time.time() - t_start
        return JSONResponse({
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
                "effnet": effnet_top3[0],
                "fused": {"label": final_label, "confidence": final_conf},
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
