from abc import ABC, abstractmethod


class BaseBackend(ABC):
    name: str
    supports_multimodal: bool
    max_concurrency: int
    # TODO: Define supported models enumeration
    # TODO: Define backend capabilities enumeration

    @abstractmethod
    def run(self, job_data: dict) -> str:
        """
        Execute the inferred task based on `job_data`.
        Returns:
            JSON-serializable result (string or dict).
        """
