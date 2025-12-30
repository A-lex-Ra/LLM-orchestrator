import os
import json
import base64
import io
from typing import Optional

from PIL import Image
import torch
from transformers import AutoProcessor, AutoModelForCausalLM

from queues.schemas.job import JobInternal
from worker.backends.base import BaseBackend


class HFLocalBackend(BaseBackend):
    """Local Hugging Face Florence-2 (VLM) backend.

    Expects `job.prompt` to be either a plain text string or a JSON string
    containing keys `text` (optional) and `image` (base64 data URI or raw base64).

    Returns a dict with a `text` field containing the generated description.
    """

    name = "hf_local"
    supports_multimodal = True

    def __init__(self, model_id: Optional[str] = None):
        self.model_id = model_id or os.getenv("HF_MODEL_ID", "microsoft/Florence-2-base")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if self.device == "cuda" else torch.float32

        # Load processor and model once per worker process
        self.processor = AutoProcessor.from_pretrained(self.model_id, use_fast=True, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_id,
            torch_dtype=dtype,
            trust_remote_code=True,
        ).to(self.device)

    def _parse_prompt(self, prompt: str):
        """Parse prompt which may be JSON with `text` and `image` keys.

        Returns (text:str|None, PIL.Image|None)
        """
        # Try JSON first
        try:
            payload = json.loads(prompt)
            text = payload.get("text")
            image_b64 = payload.get("image")
        except Exception:
            # Not JSON — treat whole prompt as text
            return prompt, None

        if not image_b64:
            return text or "", None

        # Strip data URI header if present
        if image_b64.startswith("data:"):
            try:
                image_b64 = image_b64.split(",", 1)[1]
            except Exception:
                pass

        try:
            image_bytes = base64.b64decode(image_b64)
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except Exception:
            image = None

        return text or "", image

    def run(self, job: JobInternal):
        prompt = job["prompt"]
        model_id = job.get("model_id") or self.model_id

        text, image = self._parse_prompt(prompt)

        try:
            if image is not None:
                inputs = self.processor(images=image, text=text or "", return_tensors="pt")
            else:
                inputs = self.processor(text=text or "", return_tensors="pt")

            # Move tensors to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            generated_ids = self.model.generate(**inputs, max_new_tokens=512, do_sample=False)

            description = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

            return json.dumps({"text": description})

        except Exception as e:
            # Return a simple error structure so callers can surface it
            return json.dumps({"error": str(e)})
