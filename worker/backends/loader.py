import os

from worker.backends.base import BaseBackend
from worker.backends.ollama import OllamaBackend
from worker.backends.dev import DevBackend
from worker.backends.hf_local import HFLocalBackend


def load_backend() -> BaseBackend:
    """
    Factory function to initialize the backend adapter based on environment configuration.
    Defaults to 'dev' if BACKEND env var is not set.
    """
    backend_type = os.getenv("BACKEND", "dev")

    if backend_type == "ollama":
        return OllamaBackend()
    elif backend_type in ("hf_local", "hf"):
        # Optionally allow model selection via HF_MODEL_ID env var or job.model_id
        return HFLocalBackend()
    elif backend_type == "dev":
        return DevBackend()