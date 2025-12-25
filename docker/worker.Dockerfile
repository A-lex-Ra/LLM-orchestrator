# docker/worker.Dockerfile
# ========================
# Worker container
# Consumes and executes inference jobs from the assigned priority queue

FROM python:3.11-slim

# ---- System deps ----
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ---- Python env ----
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /worker

# ---- Install deps ----
COPY requirements-worker.txt .
RUN pip install --no-cache-dir -r requirements-worker.txt

# ---- Copy code ----
COPY utils ./utils
COPY queues ./queues
COPY worker ./worker

# ---- Runtime config ----
# These are set via env in docker-compose / GCP
ENV WORKER_ID=unknown \
    WORKER_QUEUE=normal \
    MAX_CONCURRENCY=1

# ---- Entrypoint ----
CMD ["python", "-m", "worker.main"]
