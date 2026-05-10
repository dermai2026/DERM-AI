import asyncio
from contextlib import asynccontextmanager
import io
import logging
import os
import shutil
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image, ImageEnhance, ImageFile, ImageOps
from tensorflow.keras.applications.efficientnet import preprocess_input

# Optional Supabase logging
from supabase_config import log_prediction_result

from dotenv import load_dotenv
import os

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# ---------------------------------------------------------------------------
# Environment / cache
# ---------------------------------------------------------------------------
os.environ.setdefault("MPLCONFIGDIR", "/tmp/.cache/matplotlib")

# ---------------------------------------------------------------------------
# Tuneable constants  (all in one place for easy adjustment)
# ---------------------------------------------------------------------------

# Upload limits
MAX_UPLOAD_MB: float = 10.0          # Reject files larger than this
MAX_UPLOAD_BYTES: int = int(MAX_UPLOAD_MB * 1024 * 1024)
ALLOWED_MIME_PREFIXES: Tuple[str, ...] = ("image/jpeg", "image/png", "image/webp", "image/bmp")
# PIL magic-byte check — first 16 bytes are enough
ALLOWED_IMAGE_MAGIC: Tuple[bytes, ...] = (
    b"\xff\xd8\xff",        # JPEG
    b"\x89PNG",             # PNG
    b"RIFF",                # WEBP (RIFF....WEBP)
    b"BM",                  # BMP
)

# YOLO
YOLO_CONFIDENCE_THRESHOLD: float = 0.10
YOLO_IOU: float = 0.55
YOLO_IMGSZ: int = 640

# EfficientNet / fusion
EFFNET_MIN_CONFIDENCE: float = 0.90  # Threshold for "high" confidence label
EFFNET_TEMPERATURE: float = 0.9      # Temperature scaling factor

# Crop handling
CROP_MARGIN_RATIO: float = 0.15      # Expand YOLO box by 15 % on each side
MIN_BOX_AREA_RATIO: float = 0.01     # Ignore boxes < 1 % of image area
MIN_CROP_PX: int = 32                # Skip crops narrower/shorter than this

# BCC (Basal Cell Carcinoma) alert
BCC_CONFIDENCE_THRESHOLD: float = 0.60

# Confidence-level thresholds
HIGH_CONF_THRESHOLD: float = EFFNET_MIN_CONFIDENCE   # 0.90
MEDIUM_CONF_THRESHOLD: float = 0.60
HIGH_ENTROPY_THRESHOLD: float = 0.60                 # entropy_norm must exceed this for "high"
INCONCLUSIVE_CONF: float = 0.50
INCONCLUSIVE_ENTROPY: float = 0.30

# Non-diagnostic classes — worth calling out in the response
NON_DIAGNOSTIC_CLASSES: Tuple[str, ...] = ("Normal", "Unknown")

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("skin-ai")

# ---------------------------------------------------------------------------
# Directories
# ---------------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent
MODELS_DIR: Path = BASE_DIR / "models"
UPLOAD_DIR: Path = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ImageFile.LOAD_TRUNCATED_IMAGES = True

# ---------------------------------------------------------------------------
# Model candidate paths
# ---------------------------------------------------------------------------
EFFNET_TFLITE_CANDIDATES: List[Path] = [
    MODELS_DIR / "effnet_b5_new.tflite",
    MODELS_DIR / "effnet_b7_new.tflite",
    MODELS_DIR / "effnet_b5.tflite",
]

YOLO_PATHS: List[Path] = [
    MODELS_DIR / "best.pt",
    MODELS_DIR / "model_yolo.pt",
    MODELS_DIR / "yolo.pt",
]

ALLOWED_ORIGINS: List[str] = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://dermai-woad.vercel.app",
    "https://dermai-api-1026496564603.asia-southeast1.run.app",
]

# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------
RAW_CLASS_NAMES: List[str] = [
    "acne",
    "basal_cell_carcinoma",
    "eczema",
    "moles",
    "normal",
    "psoriasis",
    "unknown",
    "vitiligo",
]
CLASS_NAMES: List[str] = [label.replace("_", " ").title() for label in RAW_CLASS_NAMES]

try:
    BCC_INDEX: Optional[int] = RAW_CLASS_NAMES.index("basal_cell_carcinoma")
    BCC_CLASS_NAME: str = CLASS_NAMES[BCC_INDEX]
except ValueError:
    BCC_INDEX = None
    BCC_CLASS_NAME = "Basal Cell Carcinoma"

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _first_existing(paths: List[Path]) -> Optional[Path]:
    """Return the first path that exists on disk, or None."""
    for p in paths:
        if p.exists():
            return p
    return None


def _is_valid_image_bytes(data: bytes) -> bool:
    """
    Check the first few bytes for known image magic numbers.
    Prevents non-image files from being passed to PIL/YOLO.
    """
    for magic in ALLOWED_IMAGE_MAGIC:
        if data[: len(magic)] == magic:
            return True
    # WEBP has 'WEBP' at offset 8
    if len(data) >= 12 and data[8:12] == b"WEBP":
        return True
    return False


def _no_detection_response(yolo_time: float, total_time: float) -> JSONResponse:
    """Shared helper so the no-detection path is defined once."""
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

# ---------------------------------------------------------------------------
# Model loaders (cached — loaded once per process)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_yolo_model():
    """Load YOLO model once with graceful fallback."""
    try:
        from ultralytics import YOLO
    except Exception as exc:
        log.error("❌ Failed to import ultralytics: %s", exc)
        return None

    yolo_ckpt = _first_existing(YOLO_PATHS)
    if yolo_ckpt:
        try:
            model = YOLO(str(yolo_ckpt))
            log.info("✅ Loaded YOLO model: %s", yolo_ckpt.name)
            return model
        except Exception as exc:
            log.warning("⚠️ Failed to load YOLO from %s: %s", yolo_ckpt, exc)

    try:
        log.warning("⚠️ No local YOLO checkpoint found — trying fallback yolov8n.pt")
        model = YOLO("yolov8n.pt")
        log.info("✅ Loaded fallback YOLOv8n")
        return model
    except Exception as exc:
        log.error("❌ Fallback YOLO load failed: %s", exc)
        return None


class EffnetWrapper:
    """Thin wrapper around a TFLite interpreter for EfficientNet.

    TFLite interpreters are NOT thread-safe. Fix #21: a per-instance lock
    ensures only one thread invokes the interpreter at a time.
    """

    def __init__(self, interpreter: tf.lite.Interpreter) -> None:
        import threading
        self._lock = threading.Lock()
        self.interpreter = interpreter
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.input_idx: int = self.input_details[0]["index"]
        self.output_idx: int = self.output_details[0]["index"]
        ishape = self.input_details[0]["shape"]
        # ishape: (1, height, width, channels)
        self.input_size: Tuple[int, int] = (
            int(ishape[1]),
            int(ishape[2]),
        ) if len(ishape) == 4 else (400, 400)

    def predict(self, x: np.ndarray) -> np.ndarray:
        with self._lock:  # Fix #21: serialize interpreter calls
            self.interpreter.set_tensor(self.input_idx, x.astype(np.float32))
            self.interpreter.invoke()
            return self.interpreter.get_tensor(self.output_idx)


@lru_cache(maxsize=1)
def get_effnet_model() -> Optional[EffnetWrapper]:
    """Load EfficientNet TFLite once, trying candidates in order."""
    try:
        for tflite_path in EFFNET_TFLITE_CANDIDATES:
            if tflite_path.exists():
                wrapper = EffnetWrapper(
                    tf.lite.Interpreter(model_path=str(tflite_path))
                )
                log.info(
                    "✅ Loaded EfficientNet TFLite: %s | input=%s",
                    tflite_path.name,
                    wrapper.input_size,
                )
                return wrapper
        log.warning("⚠️ No EfficientNet TFLite model found")
        return None
    except Exception as exc:
        log.warning("⚠️ Failed to load EfficientNet: %s", exc)
        return None

# ---------------------------------------------------------------------------
# Image helpers
# ---------------------------------------------------------------------------

def enhance_image(image: Image.Image) -> Image.Image:
    """Apply contrast + sharpness enhancement to a cropped lesion."""
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image


def preprocess_image(image: Image.Image, size: Tuple[int, int]) -> np.ndarray:
    """
    Resize to (height, width) and apply EfficientNet preprocessing.
    Returns a float32 array of shape (1, H, W, 3).
    """
    height, width = size
    image = image.resize((width, height), Image.LANCZOS)
    arr = np.array(image).astype(np.float32)
    return preprocess_input(np.expand_dims(arr, axis=0))


def calibrate_probs(probs: np.ndarray, temperature: float = EFFNET_TEMPERATURE) -> np.ndarray:
    """Temperature scaling to sharpen / soften the probability distribution."""
    probs = np.exp(np.log(probs + 1e-9) / temperature)
    return probs / probs.sum()


def effnet_predict(image: Image.Image, model: EffnetWrapper) -> np.ndarray:
    """
    Run EfficientNet with weighted Test-Time Augmentation (TTA).

    Augmentation variants:
      - original          (weight 0.40 — highest influence)
      - horizontal flip   (weight 0.20)
      - vertical flip     (weight 0.20)
      - 90° rotation      (weight 0.20)

    Returns calibrated probability vector of shape (num_classes,).
    """
    x_base = preprocess_image(image, model.input_size)

    variants: List[np.ndarray] = [
        x_base,
        np.flip(x_base, axis=2),             # horizontal flip
        np.flip(x_base, axis=1),             # vertical flip
        np.rot90(x_base, k=1, axes=(1, 2)), # 90° rotation
    ]
    tta_weights = np.array([0.40, 0.20, 0.20, 0.20], dtype=np.float32)

    preds: List[np.ndarray] = [model.predict(aug) for aug in variants]
    preds_arr = np.concatenate(preds, axis=0)                # (N, num_classes)
    w = tta_weights[: preds_arr.shape[0]].reshape(-1, 1)
    combined = (preds_arr * w).sum(axis=0) / w.sum()

    return calibrate_probs(combined.squeeze())


def topk_from_probs(probs: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    """Return top-k label/confidence dicts from a probability vector."""
    k = min(k, len(CLASS_NAMES))
    idx = probs.argsort()[-k:][::-1]
    return [
        {"label": CLASS_NAMES[i], "confidence": float(np.round(probs[i], 3))}
        for i in idx
    ]


def _expand_box(
    x1: int, y1: int, x2: int, y2: int,
    img_w: int, img_h: int,
    margin_ratio: float = CROP_MARGIN_RATIO,
) -> Tuple[int, int, int, int]:
    """Add a percentage margin around a bounding box, clamped to image bounds."""
    w_box = max(0, x2 - x1)
    h_box = max(0, y2 - y1)
    mx = int(w_box * margin_ratio)
    my = int(h_box * margin_ratio)
    return (
        max(0, x1 - mx),
        max(0, y1 - my),
        min(img_w - 1, x2 + mx),
        min(img_h - 1, y2 + my),
    )


def _compute_confidence_level(
    base_conf: float,
    entropy_score: Optional[float],
    has_effnet: bool,
) -> Tuple[str, bool]:
    """
    Determine a human-readable confidence level and inconclusive flag.

    entropy_score is a CERTAINTY score (0 = maximally uncertain, 1 = certain).
    Fix #20: previously the logic required entropy_score >= HIGH_ENTROPY_THRESHOLD
    to reach "high" level, which was inverted — a high certainty score should
    *support* a high confidence level, not be a gate that blocks it.
    Now: "high" requires both high base_conf AND certainty is not low.
    "low" entropy (uncertain) can demote a medium result to low.

    Returns:
        (level, is_inconclusive)
        level ∈ {"high", "medium", "low"}
    """
    if has_effnet:
        ent = entropy_score if entropy_score is not None else 0.0
        if base_conf >= HIGH_CONF_THRESHOLD and ent >= 0.40:
            # High base confidence and not highly uncertain → high
            level = "high"
        elif base_conf >= MEDIUM_CONF_THRESHOLD:
            # Medium base confidence, but demote to low if very uncertain
            level = "medium" if ent >= 0.25 else "low"
        else:
            level = "low"
        is_inconclusive = base_conf < INCONCLUSIVE_CONF or (
            entropy_score is not None and entropy_score < INCONCLUSIVE_ENTROPY
        )
    else:
        # YOLO-only path — cap at "medium"
        level = "medium" if base_conf >= 0.70 else "low"
        is_inconclusive = False

    return level, is_inconclusive

# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

# Fix #14: use lifespan instead of deprecated @app.on_event("startup")
@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("🔄 Pre-warming models …")
    await asyncio.to_thread(get_yolo_model)
    await asyncio.to_thread(get_effnet_model)
    log.info("✅ Model pre-warming complete")
    yield  # app runs here

app = FastAPI(
    title="DermAI — Skin Disease Detection API",
    version="2.0.0",
    description="YOLO + EfficientNet fusion for skin condition classification.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/")
async def root() -> Dict[str, str]:
    return {
        "status": "online",
        "message": "DermAI Skin Disease Detection API",
        "version": "2.0.0",
    }


@app.get("/health")
async def health_check() -> Dict[str, Any]:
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
        "models_loaded": {"yolo": yolo_loaded, "efficientnet": effnet_loaded},
        "timestamp": time.time(),
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)) -> JSONResponse:
    """
    Analyse an uploaded skin image and return a fused YOLO + EfficientNet prediction.

    Steps:
      1. Validate file size and magic bytes
      2. Save to a UUID-named temp file
      3. Run YOLO detection → select candidate boxes
      4. Run EfficientNet with weighted TTA on each crop → average probabilities
      5. Fuse YOLO confidence with EfficientNet probabilities
      6. Compute entropy-based uncertainty and BCC flag
      7. Return structured JSON; log to Supabase in background
    """

    # ------------------------------------------------------------------
    # 1. Read & validate the upload before touching disk
    # ------------------------------------------------------------------
    raw = await file.read()

    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_UPLOAD_MB:.0f} MB.",
        )

    if not _is_valid_image_bytes(raw):
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Please upload a JPEG, PNG, WEBP, or BMP image.",
        )

    # ------------------------------------------------------------------
    # 2. Save to a uniquely-named temp file (no filename collisions)
    # ------------------------------------------------------------------
    ext = Path(file.filename or "upload").suffix.lower() or ".jpg"
    unique_name = f"{uuid4().hex}{ext}"
    img_path = UPLOAD_DIR / unique_name  # defined before try so finally can always reference it

    try:
        # Write bytes we already have — no second stream read needed
        await asyncio.to_thread(img_path.write_bytes, raw)
        del raw  # free memory early

        # Open image; wrap in to_thread so PIL decode doesn't block the loop
        img: Image.Image = await asyncio.to_thread(
            lambda: Image.open(img_path).convert("RGB")
        )
        img_w, img_h = img.size

        # ------------------------------------------------------------------
        # 3. Load models (cached — instant after first call)
        # ------------------------------------------------------------------
        yolo_model = get_yolo_model()
        effnet_model = get_effnet_model()

        if yolo_model is None:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "message": "Detection model unavailable. Please try again later.",
                },
            )

        t_request_start = time.time()

        # ------------------------------------------------------------------
        # 4. YOLO inference (offloaded to thread — it is CPU/GPU bound)
        # Fix #15: pass PIL image directly instead of file path (avoids second disk read)
        # ------------------------------------------------------------------
        t_yolo_start = time.time()
        results = await asyncio.to_thread(
            yolo_model.predict,
            img,               # PIL image already in memory
            save=False,
            conf=YOLO_CONFIDENCE_THRESHOLD,
            iou=YOLO_IOU,
            imgsz=YOLO_IMGSZ,
            verbose=False,
        )
        yolo_time = time.time() - t_yolo_start

        if not results or len(results[0].boxes) == 0:
            return _no_detection_response(yolo_time, time.time() - t_request_start)

        r = results[0]
        conf_list: List[float] = [float(c) for c in r.boxes.conf.tolist()]
        if not conf_list:
            return _no_detection_response(yolo_time, time.time() - t_request_start)

        # Best box — used for YOLO label + fallback if no box passes filters
        best_idx = int(np.argmax(conf_list))
        best_box = r.boxes[best_idx]
        yolo_conf = float(best_box.conf[0])
        yolo_label = (
            yolo_model.names.get(int(best_box.cls[0]), str(int(best_box.cls[0])))
            .replace("_", " ")
            .title()
        )

        # ------------------------------------------------------------------
        # 5. Select candidate boxes (confidence + area filters)
        # ------------------------------------------------------------------
        img_area = img_w * img_h
        candidate_indices: List[int] = [
            i
            for i, c in enumerate(conf_list)
            if c >= YOLO_CONFIDENCE_THRESHOLD
            and _box_area(r.boxes[i]) >= MIN_BOX_AREA_RATIO * img_area
        ]
        if not candidate_indices:
            candidate_indices = [best_idx]

        # ------------------------------------------------------------------
        # 6. Build margin-expanded, enhanced crops
        # ------------------------------------------------------------------
        crops: List[Image.Image] = []
        for idx in candidate_indices:
            box = r.boxes[idx]
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            x1_m, y1_m, x2_m, y2_m = _expand_box(x1, y1, x2, y2, img_w, img_h)

            # Skip crops that are too small for meaningful classification
            if (x2_m - x1_m) < MIN_CROP_PX or (y2_m - y1_m) < MIN_CROP_PX:
                log.debug("Skipping tiny crop (%dx%d)", x2_m - x1_m, y2_m - y1_m)
                continue

            crop_img = enhance_image(img.crop((x1_m, y1_m, x2_m, y2_m)))
            crops.append(crop_img)

        # Ensure at least the best box contributes a crop
        if not crops:
            x1, y1, x2, y2 = map(int, best_box.xyxy[0].tolist())
            x1_m, y1_m, x2_m, y2_m = _expand_box(x1, y1, x2, y2, img_w, img_h)
            crops.append(enhance_image(img.crop((x1_m, y1_m, x2_m, y2_m))))

        # ------------------------------------------------------------------
        # 7. EfficientNet inference
        # ------------------------------------------------------------------
        effnet_result: Optional[Dict[str, Any]] = None
        effnet_top3: List[Dict[str, Any]] = []
        effnet_time = 0.0
        entropy_norm: Optional[float] = None
        probs: Optional[np.ndarray] = None

        final_label = yolo_label
        final_conf = float(np.round(yolo_conf, 3))
        top2: Optional[Dict[str, Any]] = None
        top3: Optional[Dict[str, Any]] = None

        if effnet_model is not None:
            t_eff_start = time.time()

            # Run TTA on each crop in a thread; average the distributions
            prob_list: List[np.ndarray] = []
            for crop in crops:
                p = await asyncio.to_thread(effnet_predict, crop, effnet_model)
                prob_list.append(p)

            effnet_time = time.time() - t_eff_start

            probs = (
                prob_list[0]
                if len(prob_list) == 1
                else np.mean(np.stack(prob_list, axis=0), axis=0)
            )

            # Entropy-based uncertainty score (0 = max uncertainty, 1 = certain)
            eps = 1e-9
            entropy = -np.sum(probs * np.log(probs + eps))
            entropy_norm = float(
                np.clip(1.0 - entropy / np.log(len(CLASS_NAMES)), 0.0, 1.0)
            )

            effnet_top3 = topk_from_probs(probs, k=3)
            effnet_result = effnet_top3[0]

            # High-entropy fallback — re-weight the top-3 classes
            if entropy_norm < 0.25:
                weighted = np.zeros_like(probs)
                idx_top = probs.argsort()[-3:][::-1]
                fallback_weights = np.array([1.0, 0.7, 0.5], dtype=np.float32)[: len(idx_top)]
                for w_val, i_val in zip(fallback_weights, idx_top):
                    weighted[i_val] += probs[i_val] * w_val
                probs = weighted / (weighted.sum() + eps)
                effnet_top3 = topk_from_probs(probs, k=3)
                effnet_result = effnet_top3[0]
                log.info("⚠️ High entropy (%.3f) — applied top-3 weighted fallback", entropy_norm)

            # Fusion: EffNet dominates, YOLO provides a small nudge
            eff_label = effnet_top3[0]["label"]
            eff_conf = effnet_top3[0]["confidence"]
            eff_weight = float(np.clip(0.75 + 0.15 * entropy_norm, 0.0, 1.0))
            yolo_weight = 1.0 - eff_weight

            final_conf = float(np.round(eff_weight * eff_conf + yolo_weight * yolo_conf, 3))
            final_label = eff_label
            top2 = effnet_top3[1] if len(effnet_top3) > 1 else None
            top3 = effnet_top3[2] if len(effnet_top3) > 2 else None

        total_time = time.time() - t_request_start

        # ------------------------------------------------------------------
        # 8. Confidence level & inconclusive flag
        # ------------------------------------------------------------------
        confidence_level, is_inconclusive = _compute_confidence_level(
            final_conf, entropy_norm, has_effnet=effnet_model is not None
        )

        # ------------------------------------------------------------------
        # 9. BCC flag
        # ------------------------------------------------------------------
        bcc_probability: Optional[float] = None
        bcc_suspected = False
        if probs is not None and BCC_INDEX is not None and 0 <= BCC_INDEX < len(probs):
            bcc_probability = float(np.round(float(probs[BCC_INDEX]), 3))
            bcc_suspected = bcc_probability >= BCC_CONFIDENCE_THRESHOLD

        # ------------------------------------------------------------------
        # 10. Non-diagnostic class warning
        # ------------------------------------------------------------------
        is_non_diagnostic = final_label in NON_DIAGNOSTIC_CLASSES

        # ------------------------------------------------------------------
        # 11. Logging
        # ------------------------------------------------------------------
        log.info(
            "✅ %s (fused=%.3f, level=%s, entropy=%.3f) | "
            "YOLO_conf=%.3f YOLO_time=%.3fs EffNet_time=%.3fs Total=%.3fs",
            final_label,
            final_conf,
            confidence_level,
            entropy_norm if entropy_norm is not None else -1.0,
            yolo_conf,
            yolo_time,
            effnet_time,
            total_time,
        )

        # ------------------------------------------------------------------
        # 12. Build response
        # ------------------------------------------------------------------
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
                "entropy_score": (
                    round(entropy_norm, 3) if entropy_norm is not None else None
                ),
            },
            "critical_flags": {
                "bcc": {
                    "suspected": bcc_suspected,
                    "probability": bcc_probability,
                    "label": BCC_CLASS_NAME,
                },
                "non_diagnostic": is_non_diagnostic,
            },
        }

        # ------------------------------------------------------------------
        # 13. Supabase logging — fire-and-forget (truly non-blocking)
        # Fix #12: use get_running_loop() — get_event_loop() is deprecated in Python 3.10+
        # ------------------------------------------------------------------
        asyncio.get_running_loop().run_in_executor(
            None,
            _log_to_supabase,
            {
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
                "is_non_diagnostic": is_non_diagnostic,
                "bcc_probability": bcc_probability,
                "bcc_suspected": bcc_suspected,
                "timing": response_data["timing"],
                "timestamp": time.time(),
            },
        )

        return JSONResponse(content=response_data)

    except HTTPException:
        raise  # let FastAPI handle 4xx we raised intentionally

    except Exception:
        log.exception("Unhandled prediction error")
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": "Internal server error."},
        )

    finally:
        # Always clean up the temp file
        try:
            if img_path.exists():
                img_path.unlink()
        except Exception:
            pass

# ---------------------------------------------------------------------------
# Internal helpers called inside the endpoint
# ---------------------------------------------------------------------------

def _box_area(box) -> int:
    """Return the pixel area of a YOLO bounding box."""
    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
    return max(0, x2 - x1) * max(0, y2 - y1)


def _log_to_supabase(payload: Dict[str, Any]) -> None:
    """Wrapper so Supabase errors never surface to the user."""
    try:
        log_prediction_result(payload)
    except Exception as exc:
        log.warning("⚠️ Supabase logging failed: %s", exc)

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        workers=1,          # Keep to 1 — lru_cache models are per-process
        log_level="info",
    )