from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from ultralytics import YOLO
import uvicorn, shutil, os, torch, timm
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from torchvision import transforms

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

# Same transforms used in training
tfms = transforms.Compose([
    transforms.Resize((380, 380)),
    transforms.ToTensor(),
    transforms.Normalize([0.5]*3, [0.5]*3)
])

# ================================
# 🔹 FastAPI setup
# ================================
app = FastAPI(title="Skin Disease Detection API (YOLO + EffNet)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue dev server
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

    img = Image.open(img_path).convert("RGB")
    results = yolo_model.predict(source=str(img_path), save=False, conf=0.25)

    if not results or len(results[0].boxes) == 0:
        os.remove(img_path)
        return JSONResponse(content={"error": "No skin region detected"})

    # Pick YOLO’s top detection (highest confidence)
    r = results[0]
    best_idx = int(r.boxes.conf.argmax())
    box = r.boxes[best_idx]

    cls_id = int(box.cls[0])
    yolo_conf = float(box.conf[0])
    yolo_label = yolo_model.names[cls_id]
    bbox = box.xyxy[0].tolist()

    # Crop region for EffNet
    x1, y1, x2, y2 = map(int, bbox)
    crop = img.crop((x1, y1, x2, y2))
    tensor = tfms(crop).unsqueeze(0).to(DEVICE)

    # EffNet predictions (Top-3)
    with torch.no_grad():
        probs = torch.softmax(effnet_model(tensor), dim=1).cpu().numpy()[0]
        topk_idx = probs.argsort()[-3:][::-1]
        effnet_top3 = [
            {"label": CLASS_NAMES[i], "confidence": round(float(probs[i]), 3)}
            for i in topk_idx
        ]

    # Fusion
    eff_label = effnet_top3[0]["label"]
    eff_conf = effnet_top3[0]["confidence"]
    final_conf = round((yolo_conf + eff_conf) / 2, 3)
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
