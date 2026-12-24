FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    MODEL_PATH=/app/model/crop_disease_model.pth \
    CLASS_NAMES_PATH=/app/model/class_names.json \
    UPLOAD_DIR=/app/backend/uploads

WORKDIR /app

# Install CPU-only PyTorch first to keep the container slim and fast to build
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu \
        "torch>=2.2.0" "torchvision>=0.17.0"

# Install remaining backend dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
RUN grep -viE "^(torch|torchvision)" /app/backend/requirements.txt > /tmp/req.txt && \
    pip install --no-cache-dir -r /tmp/req.txt && \
    rm /tmp/req.txt

# Copy backend code, shared root-level modules, and trained PyTorch model
COPY weather_service.py weather_risk.py advice_engine.py /app/
COPY backend/ /app/backend/
COPY model/ /app/model/

RUN mkdir -p /app/backend/uploads

WORKDIR /app/backend

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
