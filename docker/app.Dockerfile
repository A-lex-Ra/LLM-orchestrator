# docker/app.Dockerfile
# =====================
# Control plane: API, scheduling, routing
# Designed to be stateless and horizontally scalable

FROM python:3.11-slim

# ---- System deps ----
# GCC is required for compiling certain Python extensions
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ---- Python env ----
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# ---- Install deps first (layer caching) ----
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- Copy application code ----
COPY app ./app
COPY queues ./queues
COPY utils ./utils

# ---- Runtime config ----
EXPOSE 8000

# ---- Entrypoint ----
# Run the application using Uvicorn. This configuration is compatible with serverless platforms like Cloud Run.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
