    # Use Python 3.13 slim base image
    FROM python:3.11-slim


    # Set working directory
    WORKDIR /app

    # --- System dependencies for YOLO + TensorFlow ---
    # Replaced libgl1-mesa-glx with libgl1 for Debian Trixie compatibility
    RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender-dev \
        libgomp1 \
        && rm -rf /var/lib/apt/lists/*

    # --- Install Python dependencies (cached layer) ---
    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt

    # --- Copy application code and models ---
    COPY . .

    # ✅ Explicitly copy your model directory (ensures inclusion in the image)
    # If your models are in backend/models, adjust path accordingly
    COPY models ./models
    COPY supabase_config.py ./supabase_config.py

    # --- Prepare runtime environment ---
    RUN mkdir -p uploads /tmp/.cache/matplotlib

    ENV PYTHONUNBUFFERED=1
    ENV MPLCONFIGDIR=/tmp/.cache/matplotlib
    ENV PORT=8080

    # --- Expose the Cloud Run port ---
    EXPOSE 8080

    # --- Optional Healthcheck ---
    # Cloud Run has its own healthcheck, but this doesn’t hurt
    HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
        CMD python -c "import requests; requests.get('http://localhost:8080/health')" || exit 1

    # --- Run the FastAPI app with uvicorn ---
    # Use uvicorn instead of python app.py for better performance and logging
    CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
