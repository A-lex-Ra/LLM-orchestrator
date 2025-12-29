# worker/main.py
"""
Entry point for the worker service.

Initialization sequence:
- Load configuration from environment variables.
- Initialize the appropriate backend adapter.
- Start the main runtime loop.
"""

import os

from worker.runtime import WorkerRuntime
from worker.backends.loader import load_backend
from utils.logger import get_logger
from utils.observability.otel import init_metrics as init_otel_metrics
from utils.observability.tracing import init_tracer

init_otel_metrics("worker")
init_tracer("worker")
logger = get_logger(__name__)


def main():
    worker_id = os.getenv("WORKER_ID", "worker-unknown")
    queue = os.getenv("WORKER_QUEUE", "normal")
    max_concurrency = int(os.getenv("MAX_CONCURRENCY", "1"))

    backend = load_backend()

    runtime = WorkerRuntime(
        worker_id=worker_id,
        queue=queue,
        backend=backend,
        max_concurrency=max_concurrency,
    )

    runtime.start()


if __name__ == "__main__":
    main()
