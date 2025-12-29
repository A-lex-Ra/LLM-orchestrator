import random
import time

from queues.schemas.job import JobInternal
from worker.backends.base import BaseBackend


class DevBackend(BaseBackend):
    def run(self, job: JobInternal):
        prompt = job["prompt"]
        # time.sleep(random.random())
        # Fallback to default model if none specified
        model_id = job["model_id"] if job["model_id"] else "gpt-oss:20b"

        return f"Echo, got prompt \'{prompt}\' for model_id \'{model_id}\'"
