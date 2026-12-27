FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    MODEL_ENGINE=onnx \
    ONNX_MODEL_PATH=/app/model/v2_effv2s_int8.onnx \
    ONNX_CLASS_NAMES_PATH=/app/model/v2_class_names.json \
    ONNX_TEMPERATURE=1.08 \
    KD_ONNX_THREADS=2 \
    MODEL_PATH=/app/model/crop_disease_model.pth \
    CLASS_NAMES_PATH=/app/model/class_names.json \
    UPLOAD_DIR=/app/backend/uploads

WORKDIR /app

# Install slim backend dependencies with ONNX Runtime (no PyTorch overhead -> fits Render Free 512 MB RAM!)
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    grep -viE "^(torch|torchvision)" /app/backend/requirements.txt > /tmp/req.txt && \
    pip install --no-cache-dir -r /tmp/req.txt && \
    rm /tmp/req.txt

# Copy backend code, shared root-level modules, and trained ONNX v2.0 model (+ v1.0 rollback metadata)
COPY weather_service.py weather_risk.py advice_engine.py /app/
COPY backend/ /app/backend/
COPY model/ /app/model/

RUN mkdir -p /app/backend/uploads

WORKDIR /app/backend

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
