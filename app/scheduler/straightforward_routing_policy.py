from app.scheduler.policy import RoutingPolicy
from queues.schemas.job import JobCreate
from utils.config import normalize_queue, DEFAULT_QUEUES


class StraightforwardRoutingPolicy(RoutingPolicy):
    """
    Basic routing policy that directly maps job priority to queue names.
    """
    def submit(self, job: JobCreate) -> str:
        job.priority = normalize_queue(job.priority)
        if job.priority in DEFAULT_QUEUES:
            return job.priority
        else:
            # Fallback for unrecognized priorities
            print(f"Warning: Received unrecognized job priority '{job.priority}'. Defaulting to standard queueing.")
            return job.priority
