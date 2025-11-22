import os
from pathlib import Path
import shutil
import time
import logging
from typing import Tuple, List, Dict, Any, Optional
from uuid import uuid4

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

# Prediction thresholds / heuristics
YOLO_CONFIDENCE_THRESHOLD = 0.10
EFFNET_MIN_CONFIDENCE = 0.90      # "High confidence" threshold for fused predictions
BCC_CONFIDENCE_THRESHOLD = 0.60   # Threshold to flag BCC as "suspected"

# Cropping / detection heuristics
CROP_MARGIN_RATIO = 0.15          # 15% margin around YOLO box
MIN_BOX_AREA_RATIO = 0.01         # Ignore boxes <1% of image area when possible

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
    "https://dermai-api-1026496564603.asia-southeast1.run.app",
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
    """Load YOLO model once with graceful fallback."""
    try:
        from ultralytics import YOLO
    except Exception as e:
        log.error(f"❌ Failed to import ultralytics.YOLO: {e}")
        return None

    # Try local checkpoints first
    yolo_ckpt = _first_existing(YOLO_PATHS)
    if yolo_ckpt:
        try:
            model = YOLO(str(yolo_ckpt))
            log.info(f"✅ Loaded YOLO model: {yolo_ckpt.name}")
            return model
        except Exception as e:
            log.warning(f"⚠️ Failed to load YOLO from {yolo_ckpt}: {e}")

    # Fallback to yolov8n.pt
    try:
        log.warning("⚠️ No YOLO checkpoint found, trying fallback yolov8n.pt")
        model = YOLO("yolov8n.pt")
        log.info("✅ Loaded fallback YOLOv8n model")
        return model
    except Exception as e:
        log.error(f"❌ Failed to load fallback YOLOv8n model: {e}")
        return None

# =========================
# EfficientNet TFLite
# =========================
class EffnetWrapper:
    """Wrap TFLite EfficientNet."""
    def __init__(self, interpreter: tf.lite.Interpreter):
        self.interpreter = interpreter
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.input_idx = self.input_details[0]["index"]
        self.output_idx = self.output_details[0]["index"]
        ishape = self.input_details[0]["shape"]
        # ishape: (1, height, width, channels)
        self.input_size: Tuple[int, int] = (
            int(ishape[1]),
            int(ishape[2]),
        ) if len(ishape) == 4 else (400, 400)

    def predict(self, x: np.ndarray) -> np.ndarray:
        self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
        self.interpreter.invoke()
        return self.interpreter.get_tensor(self.output_idx)

@lru_cache(maxsize=1)
def get_effnet_model() -> Optional[EffnetWrapper]:
    """Load EfficientNet TFLite once."""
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
    "acne",
    "basal_cell_carcinoma",
    "eczema",
    "moles",
    "normal",
    "psoriasis",
    "unknown",
    "vitiligo",
]
CLASS_NAMES = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

# Index of BCC class for convenience
try:
    BCC_INDEX = RAW_CLASS_NAMES.index("basal_cell_carcinoma")
    BCC_CLASS_NAME = CLASS_NAMES[BCC_INDEX]
except ValueError:
    BCC_INDEX = None
    BCC_CLASS_NAME = "Basal Cell Carcinoma"

def enhance_image(image: Image.Image) -> Image.Image:
    """Basic contrast/sharpness enhancement on the cropped lesion."""
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image

def preprocess_image(image: Image.Image, size: Tuple[int, int]) -> np.ndarray:
    """
    Resize and preprocess for EfficientNet.

    `size` is treated as (height, width).
    """
    height, width = size
    image = image.resize((width, height), Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    arr = np.expand_dims(arr, axis=0)
    return preprocess_input(arr)

def calibrate_probs(probs: np.ndarray, temperature: float = 0.9) -> np.ndarray:
    """Simple temperature scaling on probability distribution."""
    probs = np.exp(np.log(probs + 1e-9) / temperature)
    return probs / np.sum(probs)

def effnet_predict(image: Image.Image, model: EffnetWrapper) -> np.ndarray:
    """
    Run EfficientNet with lightweight TTA.

    Variants:
      - original (higher weight)
      - horizontal flip
      - vertical flip
      - 90° rotation
    """
    x_base = preprocess_image(image, model.input_size)

    # TTA variants on preprocessed batch
    variants: List[np.ndarray] = [
        x_base,                                 # base
        np.flip(x_base, axis=2),               # horizontal flip (width)
        np.flip(x_base, axis=1),               # vertical flip (height)
        np.rot90(x_base, k=1, axes=(1, 2)),    # 90° rotation
    ]

    # Weights – original has higher influence
    weights = np.array([0.4, 0.2, 0.2, 0.2], dtype=np.float32)[: len(variants)]

    preds: List[np.ndarray] = []
    for aug in variants:
        preds.append(model.predict(aug))

    # preds: list of (1, num_classes) → (N, num_classes)
    preds_arr = np.concatenate(preds, axis=0)
    w = weights[: preds_arr.shape[0]].reshape(-1, 1)
    combined = (preds_arr * w).sum(axis=0) / w.sum()

    probs = combined.squeeze()
    probs = calibrate_probs(probs, temperature=0.9)
    return probs

def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [
        {
            "label": CLASS_NAMES[i],
            "confidence": float(np.round(probs[i], 3)),
        }
        for i in idx
    ]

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
    return {
        "status": "online",
        "message": "Skin Disease Detection API",
        "version": "1.0.0",
    }

@app.get("/health")
async def health_check():
    yolo_loaded = get_yolo_model() is not None
    effnet_loaded = get_effnet_model() is not None

    if yolo_loaded and effnet_loaded:
        status = "healthy"
    elif yolo_loaded or effnet_loaded:
        status = "degraded"
    else:
        status = "down"

    return {
        "status": status,
        "models_loaded": {
            "yolo": yolo_loaded,
            "efficientnet": effnet_loaded,
        },
        "timestamp": time.time(),
    }

@app.post("/predict")
def predict(file: UploadFile = File(...)):
    """
    Main prediction endpoint.

    Improvements vs previous version:
      - Unique filename per request (no collisions in uploads/)
      - YOLO timing measured separately
      - YOLO crop expanded with margin; multiple boxes aggregated
      - EffNet TTA with weighted variants
      - Entropy-based uncertainty handling
      - Confidence level & BCC flag in response
      - Safer handling when models fail to load
    """
    # Generate a unique filename to avoid clashes
    ext = Path(file.filename).suffix or ".jpg"
    unique_name = f"{uuid4().hex}{ext}"
    img_path = UPLOAD_DIR / unique_name

    try:
        # Save uploaded file
        with open(img_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Open as RGB
        img = Image.open(img_path).convert("RGB")
        img_w, img_h = img.size

        # Load models
        yolo_model = get_yolo_model()
        effnet_model = get_effnet_model()

        if yolo_model is None:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "message": "Detection model is not available. Please try again later.",
                },
            )

        t_request_start = time.time()

        # YOLO detection
        t_yolo_start = time.time()
        results = yolo_model.predict(
            source=str(img_path),
            save=False,
            conf=YOLO_CONFIDENCE_THRESHOLD,
            iou=0.55,
            imgsz=640,
            verbose=False,
        )
        yolo_time = time.time() - t_yolo_start

        # Handle no detection
        if not results or len(results[0].boxes) == 0:
            total_time = time.time() - t_request_start
            return JSONResponse(
                status_code=200,
                content={
                    "success": False,
                    "message": "No skin region detected. Please use a clearer or closer image.",
                    "top1": None,
                    "top2": None,
                    "top3": None,
                    "timing": {
                        "yolo_seconds": round(yolo_time, 3),
                        "effnet_seconds": 0.0,
                        "total_seconds": round(total_time, 3),
                    },
                },
            )

        r = results[0]

        # Build list of candidate boxes
        conf_list = [float(c) for c in r.boxes.conf.tolist()]
        if not conf_list:
            total_time = time.time() - t_request_start
            return JSONResponse(
                status_code=200,
                content={
                    "success": False,
                    "message": "No skin region detected. Please use a clearer or closer image.",
                    "top1": None,
                    "top2": None,
                    "top3": None,
                    "timing": {
                        "yolo_seconds": round(yolo_time, 3),
                        "effnet_seconds": 0.0,
                        "total_seconds": round(total_time, 3),
                    },
                },
            )

        best_idx = int(np.argmax(conf_list))
        best_box = r.boxes[best_idx]
        best_cls_id = int(best_box.cls[0])
        yolo_conf = float(best_box.conf[0])
        yolo_label = (
            yolo_model.names.get(best_cls_id, str(best_cls_id))
            .replace("_", " ")
            .title()
        )

        # Select candidate indices by threshold and area
        img_area = img_w * img_h
        candidate_indices: List[int] = []
        for i, c in enumerate(conf_list):
            box = r.boxes[i]
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            w_box = max(0, x2 - x1)
            h_box = max(0, y2 - y1)
            area = w_box * h_box
            if c >= YOLO_CONFIDENCE_THRESHOLD and area >= MIN_BOX_AREA_RATIO * img_area:
                candidate_indices.append(i)

        # Fallback to best box if nothing passed the filters
        if not candidate_indices:
            candidate_indices = [best_idx]

        # Build enhanced crops for EfficientNet
        crops: List[Image.Image] = []
        for idx in candidate_indices:
            box = r.boxes[idx]
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            w_box = max(0, x2 - x1)
            h_box = max(0, y2 - y1)

            # Expand box with margin
            margin_x = int(w_box * CROP_MARGIN_RATIO)
            margin_y = int(h_box * CROP_MARGIN_RATIO)
            x1_m = max(0, x1 - margin_x)
            y1_m = max(0, y1 - margin_y)
            x2_m = min(img_w - 1, x2 + margin_x)
            y2_m = min(img_h - 1, y2 + margin_y)

            crop_img = img.crop((x1_m, y1_m, x2_m, y2_m))
            crop_img = enhance_image(crop_img)
            crops.append(crop_img)

        # Defaults – YOLO-only result
        effnet_result: Optional[Dict[str, Any]] = None
        effnet_top3: List[Dict[str, Any]] = []
        effnet_time = 0.0
        entropy_norm: Optional[float] = None
        probs: Optional[np.ndarray] = None

        final_label = yolo_label
        final_conf = float(np.round(yolo_conf, 3))
        top2 = None
        top3 = None

        # EfficientNet (if available)
        if effnet_model is not None and crops:
            t_eff_start = time.time()

            # Run EffNet on all candidate crops and average
            prob_list: List[np.ndarray] = []
            for crop in crops:
                prob_list.append(effnet_predict(crop, effnet_model))

            effnet_time = time.time() - t_eff_start

            if len(prob_list) == 1:
                probs = prob_list[0]
            else:
                probs = np.mean(np.stack(prob_list, axis=0), axis=0)

            # Entropy-based uncertainty
            eps = 1e-9
            entropy = -np.sum(probs * np.log(probs + eps))
            entropy_norm = float(
                np.clip(1.0 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)
            )

            effnet_top3 = topk_from_probs(probs, k=3)
            effnet_result = effnet_top3[0]

            # High-entropy fallback – re-weight top-3 classes
            if entropy_norm < 0.25:
                weighted = np.zeros_like(probs)
                idx_top = probs.argsort()[-3:][::-1]
                weights = np.array([1.0, 0.7, 0.5], dtype=np.float32)[: len(idx_top)]
                for w_val, i_val in zip(weights, idx_top):
                    weighted[i_val] += probs[i_val] * w_val
                probs = weighted / (weighted.sum() + 1e-9)
                effnet_top3 = topk_from_probs(probs, k=3)
                effnet_result = effnet_top3[0]
                log.info("⚠️ High entropy — applied top-3 weighted fallback")

            # Fusion: EffNet dominates but YOLO nudges the final score
            eff_label = effnet_top3[0]["label"]
            eff_conf = effnet_top3[0]["confidence"]

            eff_weight = 0.75 + 0.15 * (entropy_norm if entropy_norm is not None else 0.5)
            eff_weight = float(np.clip(eff_weight, 0.0, 1.0))
            yolo_weight = 1.0 - eff_weight

            final_conf = float(
                np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3)
            )
            final_label = eff_label
            top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
            top3 = effnet_top3[2] if len(effnet_top3) > 2 else None

        # Compute total time
        total_time = time.time() - t_request_start

        # Confidence level & BCC flag
        entropy_score = entropy_norm if entropy_norm is not None else None

        # Confidence level heuristic
        if effnet_result is not None:
            base_conf = final_conf
            if base_conf >= EFFNET_MIN_CONFIDENCE and (entropy_score or 0.0) >= 0.6:
                confidence_level = "high"
            elif base_conf >= 0.6:
                confidence_level = "medium"
            else:
                confidence_level = "low"

            is_inconclusive = base_conf < 0.5 or (entropy_score is not None and entropy_score < 0.3)
        else:
            base_conf = final_conf
            if base_conf >= 0.7:
                confidence_level = "medium"
            elif base_conf >= 0.4:
                confidence_level = "low"
            else:
                confidence_level = "low"
            is_inconclusive = False

        # BCC probability / flag (if EffNet ran)
        bcc_probability: Optional[float] = None
        bcc_suspected = False
        if probs is not None and BCC_INDEX is not None and 0 <= BCC_INDEX < len(probs):
            bcc_probability = float(np.round(float(probs[BCC_INDEX]), 3))
            if bcc_probability >= BCC_CONFIDENCE_THRESHOLD:
                bcc_suspected = True

        # Logging line – clearly distinguish confidences vs times
        log.info(
            "✅ Prediction: %s (fused=%.3f, level=%s) | YOLO_conf=%.3f, EffNet_time=%.3fs, YOLO_time=%.3fs, Total_time=%.3fs",
            final_label,
            final_conf,
            confidence_level,
            yolo_conf,
            effnet_time,
            yolo_time,
            total_time,
        )

        response_data: Dict[str, Any] = {
            "success": True,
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
                "total_seconds": round(total_time, 3),
            },
            "confidence": {
                "level": confidence_level,
                "is_inconclusive": is_inconclusive,
                "entropy_score": round(entropy_score, 3) if entropy_score is not None else None,
            },
            "critical_flags": {
                "bcc": {
                    "suspected": bcc_suspected,
                    "probability": bcc_probability,
                    "label": BCC_CLASS_NAME,
                }
            },
        }

        # Best-effort Supabase logging (non-blocking for user)
        try:
            log_payload = {
                "filename": file.filename,
                "stored_filename": unique_name,
                "yolo_label": yolo_label,
                "yolo_confidence": yolo_conf,
                "effnet_top1": effnet_result,
                "effnet_top2": top2,
                "effnet_top3": top3,
                "fused_label": final_label,
                "fused_confidence": final_conf,
                "confidence_level": confidence_level,
                "is_inconclusive": is_inconclusive,
                "bcc_probability": bcc_probability,
                "bcc_suspected": bcc_suspected,
                "timing": response_data["timing"],
                "timestamp": time.time(),
            }
            log_prediction_result(log_payload)
        except Exception as e:
            log.warning(f"⚠️ Supabase logging failed: {e}")

        return JSONResponse(content=response_data)

    except Exception as e:
        log.exception("Prediction error")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": f"Internal server error: {str(e)}",
            },
        )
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
