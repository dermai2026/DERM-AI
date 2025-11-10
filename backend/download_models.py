#!/usr/bin/env python3
"""
📦 Download model files for Render deployment (using gdown)
- Handles Google Drive confirm pages automatically
- Detects and deletes invalid (HTML) downloads
"""
import os
from pathlib import Path
import gdown

# ==============================
# 🔹 Paths
# ==============================
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

# ==============================
# 🔹 Model file mappings
# ==============================
MODEL_FILES = {
    # Replace with your own file IDs if needed
    "best.pt": "19RAN6nHpgZWFvgWaTeA27d98rs-sM-8n",
    "effnet_b5_new.tflite": "1a_lSKuA2D6CF4uI7pXs3jQz4BFPpnxak",
    "effnet_b5_new.keras": "1q7jLWigDOMg-77hFEKG96z_QGd4arD91",
}

# ==============================
# 🔹 Helper
# ==============================
def is_html_file(filepath: Path) -> bool:
    """Check if a file accidentally contains HTML instead of model bytes"""
    try:
        with open(filepath, "rb") as f:
            head = f.read(64)
        return head.strip().startswith(b"<") or b"html" in head.lower()
    except Exception:
        return False

# ==============================
# 🔹 Download main
# ==============================
def main():
    print("\n" + "=" * 60)
    print("🔽 Downloading Model Files from Google Drive (via gdown)")
    print("=" * 60 + "\n")

    success, fail = 0, 0

    for filename, file_id in MODEL_FILES.items():
        dest = MODELS_DIR / filename
        url = f"https://drive.google.com/uc?id={file_id}"

        # Skip existing valid files
        if dest.exists() and not is_html_file(dest):
            size_mb = dest.stat().st_size / 1024 / 1024
            print(f"✅ {filename} already exists ({size_mb:.1f} MB)")
            success += 1
            continue

        print(f"⬇️  Downloading {filename} ...")
        try:
            gdown.download(url, str(dest), quiet=False)

            # Validate file contents
            if not dest.exists() or dest.stat().st_size < 1 or is_html_file(dest):
                print(f"❌ {filename} appears invalid (HTML or empty file). Removing...")
                dest.unlink(missing_ok=True)
                fail += 1
                continue

            size_mb = dest.stat().st_size / 1024 / 1024
            print(f"✅ Downloaded {filename} ({size_mb:.1f} MB)")
            success += 1

        except Exception as e:
            print(f"❌ Failed to download {filename}: {e}")
            fail += 1

    print("\n" + "=" * 60)
    if fail == 0:
        print(f"✅ Successfully downloaded all {success} model files!")
    else:
        print(f"⚠️  Downloaded {success}, failed {fail}. Check IDs or file access.")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
