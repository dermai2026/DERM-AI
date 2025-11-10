#!/usr/bin/env python3
"""
Download model files from Google Drive during deployment
"""
import os
import sys
from pathlib import Path
import requests
from tqdm import tqdm

MODELS_DIR = Path(__file__).parent / "models"
MODELS_DIR.mkdir(exist_ok=True)

# 🔑 REPLACE THESE WITH YOUR ACTUAL FILE IDs FROM STEP 2
MODEL_FILES = {
    "best.pt": "19RAN6nHpgZWFvgWaTeA27d98rs-sM-8n",
    "effnet_b5_new.tflite": "1a_lSKuA2D6CF4uI7pXs3jQz4BFPpnxak",
    "effnet_b5_new.keras": "1q7jLWigDOMg-77hFEKG96z_QGd4arD91"
}

def download_from_gdrive(file_id: str, destination: Path):
    """Download a file from Google Drive with progress bar"""
    
    if destination.exists():
        print(f"✓ {destination.name} already exists ({destination.stat().st_size / 1024 / 1024:.1f} MB)")
        return True
    
    print(f"\n⬇️  Downloading {destination.name}...")
    
    # Google Drive direct download URL
    URL = "https://docs.google.com/uc?export=download"
    
    session = requests.Session()
    response = session.get(URL, params={'id': file_id}, stream=True)
    
    # Handle the virus scan warning for large files
    token = None
    for key, value in response.cookies.items():
        if key.startswith('download_warning'):
            token = value
            break
    
    if token:
        params = {'id': file_id, 'confirm': token}
        response = session.get(URL, params=params, stream=True)
    
    # Check if download was successful
    if response.status_code != 200:
        print(f"❌ Failed to download {destination.name}")
        print(f"   Status code: {response.status_code}")
        return False
    
    # Get file size for progress bar
    total_size = int(response.headers.get('content-length', 0))
    
    # Download with progress bar
    block_size = 8192
    with open(destination, 'wb') as f:
        if total_size:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=destination.name) as pbar:
                for chunk in response.iter_content(block_size):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        else:
            # No content-length header, download without progress bar
            for chunk in response.iter_content(block_size):
                if chunk:
                    f.write(chunk)
    
    file_size = destination.stat().st_size / 1024 / 1024
    print(f"✅ Downloaded {destination.name} ({file_size:.1f} MB)")
    return True

def main():
    print("\n" + "="*60)
    print("🔽 Downloading Model Files from Google Drive")
    print("="*60 + "\n")
    
    # Check if file IDs are configured
    unconfigured = [name for name, fid in MODEL_FILES.items() 
                    if "YOUR_" in fid or not fid]
    
    if unconfigured:
        print("⚠️  WARNING: Some models don't have file IDs configured:")
        for name in unconfigured:
            print(f"   - {name}")
        print("\n💡 Edit download_models.py and add your Google Drive file IDs")
        print("   See Step 2 in the setup guide for instructions.\n")
        sys.exit(1)
    
    success_count = 0
    fail_count = 0
    
    for filename, file_id in MODEL_FILES.items():
        destination = MODELS_DIR / filename
        try:
            if download_from_gdrive(file_id, destination):
                success_count += 1
            else:
                fail_count += 1
        except Exception as e:
            print(f"❌ Error downloading {filename}: {e}")
            fail_count += 1
    
    print("\n" + "="*60)
    if fail_count == 0:
        print(f"✅ Successfully downloaded all {success_count} model files!")
    else:
        print(f"⚠️  Downloaded {success_count} files, {fail_count} failed")
        sys.exit(1)
    print("="*60 + "\n")

if __name__ == "__main__":
    main()