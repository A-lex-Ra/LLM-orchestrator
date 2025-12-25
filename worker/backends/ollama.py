from queues.schemas.job import JobInternal
from worker.backends.base import BaseBackend
import ollama


class OllamaBackend(BaseBackend):
    def run(self, job: JobInternal):
        prompt = job["prompt"]
        # Fallback to default model if none specified
        model_id = job["model_id"] if job["model_id"] else "gpt-oss:20b"

        response = ollama.chat(
            model=model_id,
            messages=[{"role": "user", "content": prompt}]
        )

        return response["message"]["content"]
