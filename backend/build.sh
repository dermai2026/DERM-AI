#!/bin/bash
# Render build script

set -e  # Exit on any error

echo "========================================="
echo "🚀 Starting Build Process"
echo "========================================="

echo ""
echo "📦 Step 1: Upgrading pip..."
pip install --upgrade pip

echo ""
echo "📦 Step 2: Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "🔽 Step 3: Downloading model files..."
python download_models.py

echo ""
echo "========================================="
echo "✅ Build Complete!"
echo "========================================="