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

from supabase_config import log_prediction_result 

# Set matplotlib cache to tmp to avoid IO issues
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

# List of model candidate paths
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

# Allowed CORS origins - IMPORTANT: Update this with your actual frontend URL
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://dermai-woad.vercel.app",
    "https://dermai-api-1026496564603.asia-southeast1.run.app"
]

# Utility: find first existing file in list
def _first_existing(paths: List[Path]) -> Optional[Path]:
    for p in paths:
        if p.exists():
            return p
    return None

# Lazy load models with caching
from functools import lru_cache

@lru_cache(maxsize=1)
def get_yolo_model():
    """Load YOLO model (cached)"""
    try:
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
    except Exception as e:
        log.error(f"❌ Failed to load YOLO: {e}")
        raise

@lru_cache(maxsize=1)
def get_effnet_model():
    """Load EfficientNet TFLite model (cached)"""
    try:
        import tensorflow as tf
        
        for tflite_path in EFFNET_TFLITE_CANDIDATES:
            if tflite_path.exists():
                interpreter = tf.lite.Interpreter(model_path=str(tflite_path))
                interpreter.allocate_tensors()
                
                input_details = interpreter.get_input_details()
                output_details = interpreter.get_output_details()
                
                # Get input size
                ishape = input_details[0]["shape"]
                if len(ishape) == 4:
                    h, w = int(ishape[1]), int(ishape[2])
                else:
                    h, w = 400, 400
                
                log.info(f"✅ Loaded EfficientNet TFLite: {tflite_path.name} ({h}x{w})")
                return {
                    "interpreter": interpreter,
                    "input_details": input_details,
                    "output_details": output_details,
                    "input_size": (h, w)
                }
        
        log.warning("⚠️ No EfficientNet model found, predictions will use YOLO only")
        return None
        
    except Exception as e:
        log.warning(f"⚠️ Failed to load EfficientNet: {e}")
        return None

# Preprocessing utils
RAW_CLASS_NAMES = [
    "acne", "basal_cell_carcinoma", "eczema", "moles", "normal",
    "psoriasis", "unknown", "vitiligo"
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

def enhance_image(image: Image.Image) -> Image.Image:
    """Enhance image contrast and sharpness"""
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image

def preprocess_image(image: Image.Image, size: Tuple[int, int]) -> np.ndarray:
    """Preprocess image for EfficientNet"""
    h, w = size
    image = image.resize((w, h), Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)
    # Simple normalization (replace with proper preprocess_input if needed)
    arr = (arr / 127.5) - 1.0
    return arr

def effnet_predict(image: Image.Image, effnet_model: dict) -> np.ndarray:
    """Run EfficientNet inference with TTA"""
    if effnet_model is None:
        return None
    
    interpreter = effnet_model["interpreter"]
    input_idx = effnet_model["input_details"][0]["index"]
    output_idx = effnet_model["output_details"][0]["index"]
    input_size = effnet_model["input_size"]
    
    x_base = preprocess_image(image, input_size)
    preds = []
    
    # TTA variants
    variants = [
        x_base,
        np.flip(x_base, axis=2),  # horizontal flip
        np.flip(x_base, axis=1),  # vertical flip
        np.rot90(x_base, 1, (1, 2)),  # rotate 90°
    ]
    
    for aug in variants:
        interpreter.set_tensor(input_idx, aug.astype(np.float32))
        interpreter.invoke()
        preds.append(interpreter.get_tensor(output_idx))
    
    probs = np.mean(preds, axis=0).squeeze()
    
    # Temperature calibration
    temperature = 0.9
    probs = np.exp(np.log(probs + 1e-9) / temperature)
    probs = probs / np.sum(probs)
    
    # BCC boost
    bcc_idx = CLASS_NAMES.index("Basal Cell Carcinoma")
    if 0.05 < probs[bcc_idx] < 0.20:
        probs[bcc_idx] *= 1.25
        probs /= probs.sum()
    
    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    """Get top-k predictions"""
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [{"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))} for i in idx]

# FastAPI app
app = FastAPI(title="Skin Disease Detection API")

# CORS Middleware - Fixed to work with credentials
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Specific origins instead of "*"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "status": "online",
        "message": "Skin Disease Detection API",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    yolo_loaded = False
    effnet_loaded = False
    
    try:
        yolo_model = get_yolo_model()
        yolo_loaded = yolo_model is not None
    except:
        pass
    
    try:
        effnet_model = get_effnet_model()
        effnet_loaded = effnet_model is not None
    except:
        pass
    
    return {
        "status": "healthy" if yolo_loaded else "degraded",
        "models_loaded": {
            "yolo": yolo_loaded,
            "efficientnet": effnet_loaded
        },
        "timestamp": time.time()
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Prediction endpoint"""
    img_path = UPLOAD_DIR / file.filename
    
    try:
        # Save uploaded file
        with open(img_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        img = Image.open(img_path).convert("RGB")
        
        # Load models
        yolo_model = get_yolo_model()
        effnet_model = get_effnet_model()
        
        t_start_total = time.time()
        
        # YOLO detection
        t0 = time.time()
        results = yolo_model.predict(
            source=str(img_path),
            save=False,
            conf=0.25,
            iou=0.55,
            imgsz=640,
            verbose=False
        )
        yolo_time = time.time() - t0
        
        if not results or len(results[0].boxes) == 0:
            return JSONResponse(
                content={"error": "No skin region detected"},
                status_code=400
            )
        
        # Get best detection
        r = results[0]
        best_idx = int(r.boxes.conf.argmax())
        box = r.boxes[best_idx]
        cls_id = int(box.cls[0])
        yolo_conf = float(box.conf[0])
        
        yolo_label_raw = (
            yolo_model.names.get(cls_id, str(cls_id))
            if isinstance(yolo_model.names, dict)
            else str(cls_id)
        )
        yolo_label = yolo_label_raw.replace("_", " ").title()
        
        # Crop detected region
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        crop = img.crop((x1, y1, x2, y2))
        crop = enhance_image(crop)
        
        # EfficientNet inference
        effnet_time = 0.0
        final_label = yolo_label
        final_conf = float(np.round(yolo_conf, 3))
        top2 = None
        top3 = None
        effnet_result = None
        
        if effnet_model is not None:
            try:
                t1 = time.time()
                probs = effnet_predict(crop, effnet_model)
                effnet_time = time.time() - t1
                
                if probs is not None:
                    effnet_top3 = topk_from_probs(probs, k=3)
                    effnet_result = effnet_top3[0]
                    
                    # Fusion logic
                    eff_label = effnet_top3[0]["label"]
                    eff_conf = effnet_top3[0]["confidence"]
                    
                    eff_weight = 0.75
                    yolo_weight = 0.25
                    final_conf = float(np.round(
                        eff_weight * eff_conf + yolo_weight * yolo_conf, 3
                    ))
                    final_label = eff_label
                    
                    top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
                    top3 = effnet_top3[2] if len(effnet_top3) > 2 else None
            except Exception as e:
                log.error(f"EfficientNet inference failed: {e}")
        
        total_time = time.time() - t_start_total
        
        log.info(
            f"Prediction: {final_label} ({final_conf:.2f}) | "
            f"YOLO: {yolo_time:.3f}s, Effnet: {effnet_time:.3f}s, "
            f"Total: {total_time:.3f}s"
        )
        
        return JSONResponse(content={
            "top1": {
                "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
                "effnet": effnet_result,
                "fused": {"label": final_label, "confidence": final_conf},
            },
            "top2": top2,
            "top3": top3,
            "timing": {
                "yolo_seconds": round(yolo_time, 3),
                "effnet_seconds": round(effnet_time, 3),
                "total_seconds": round(total_time, 3)
            }
        })
    
    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )
    
    finally:
        # Cleanup uploaded file
        try:
            if img_path.exists():
                os.remove(img_path)
        except Exception:
            pass

if __name__ == "__main__":
    import uvicorn
    # Cloud Run provides PORT environment variable
    port = int(os.environ.get("PORT", 8080))  # Changed from 8000 to 8080
    uvicorn.run(app, host="0.0.0.0", port=port)