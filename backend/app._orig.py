from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from ultralytics import YOLO
import uvicorn, shutil, os, torch, timm, cv2
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps
from torchvision import transforms
import numpy as np

# ================================
# 🔹 Load YOLO model
# ================================
YOLO_MODEL_PATH = "models/model_yolo.pt"
yolo_model = YOLO(YOLO_MODEL_PATH)

# ================================
# 🔹 Load EfficientNet model
# ================================
EFFNET_MODEL_PATH = "models/effnet_b5.pth"
CLASS_NAMES = ["acne", "eczema", "moles", "psoriasis", "unknown", "normal"]

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

effnet_model = timm.create_model("efficientnet_b5", pretrained=False, num_classes=len(CLASS_NAMES))
effnet_model.load_state_dict(torch.load(EFFNET_MODEL_PATH, map_location=DEVICE))
effnet_model.to(DEVICE)
effnet_model.eval()

# ================================
# 🔹 Preprocessing (aligned with training)
# ================================
base_tfms = transforms.Compose([
    transforms.Resize((380, 380)),              # match EffNet input size
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5],       # match training normalization
                         [0.5, 0.5, 0.5]),
])

# TTA augmentations (light augmentations only)
tta_transforms = [
    lambda img: img,
    lambda img: ImageOps.mirror(img),        # horizontal flip
    lambda img: img.rotate(15),              # rotate +15
    lambda img: img.rotate(-15),             # rotate -15
]

def apply_clahe(pil_img):
    """ Apply CLAHE enhancement to improve contrast for skin textures """
    img_cv = np.array(pil_img)[:, :, ::-1]  # PIL → OpenCV (BGR)
    lab = cv2.cvtColor(img_cv, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    limg = cv2.merge((cl, a, b))
    enhanced = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
    return Image.fromarray(cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB))  # back to PIL

def tta_predict(img):
    """ Run inference with TTA and return averaged probabilities """
    probs_list = []
    with torch.no_grad():
        for aug in tta_transforms:
            aug_img = aug(img)
            tensor = base_tfms(aug_img).unsqueeze(0).to(DEVICE)
            probs = torch.softmax(effnet_model(tensor), dim=1).cpu().numpy()[0]
            probs_list.append(probs)
    avg_probs = sum(probs_list) / len(probs_list)
    return avg_probs


# ================================
# 🔹 FastAPI setup
# ================================
app = FastAPI(title="Skin Disease Detection API (YOLO + EffNet + CLAHE + TTA)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


# ================================
# 🔹 Prediction Endpoint
# ================================
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_path = UPLOAD_DIR / file.filename
    with open(img_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Open original image
    img = Image.open(img_path).convert("RGB")

    # 🔹 Apply CLAHE before YOLO detection
    enhanced_img = apply_clahe(img)

    # Run YOLO on enhanced image
    results = yolo_model.predict(source=np.array(enhanced_img), save=False, conf=0.25)

    if not results or len(results[0].boxes) == 0:
        os.remove(img_path)
        return JSONResponse(content={"error": "No skin region detected"})

    r = results[0]
    best_idx = int(r.boxes.conf.argmax())
    box = r.boxes[best_idx]

    cls_id = int(box.cls[0])
    yolo_conf = float(box.conf[0])
    yolo_label = yolo_model.names[cls_id]
    bbox = box.xyxy[0].tolist()

    # Crop detected region
    x1, y1, x2, y2 = map(int, bbox)
    crop = enhanced_img.crop((x1, y1, x2, y2))

    # 🔹 EfficientNet with TTA on CLAHE crop
    probs = tta_predict(crop)
    topk_idx = probs.argsort()[-3:][::-1]
    effnet_top3 = [
        {"label": CLASS_NAMES[i], "confidence": round(float(probs[i]), 3)}
        for i in topk_idx
    ]

    # 🔹 Fusion (weighted: YOLO 0.4, EffNet 0.6)
    eff_label = effnet_top3[0]["label"]
    eff_conf = effnet_top3[0]["confidence"]
    final_conf = round((0.4 * yolo_conf + 0.6 * eff_conf), 3)
    final_label = eff_label if eff_conf >= yolo_conf else yolo_label

    os.remove(img_path)

    return JSONResponse(content={
        "top1": {
            "yolo": {"label": yolo_label, "confidence": round(yolo_conf, 3)},
            "effnet": effnet_top3[0],
            "fused": {"label": final_label, "confidence": final_conf}
        },
        "top2": effnet_top3[1] if len(effnet_top3) > 1 else None,
        "top3": effnet_top3[2] if len(effnet_top3) > 2 else None
    })


# ================================
# 🔹 Run server
# ================================
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
