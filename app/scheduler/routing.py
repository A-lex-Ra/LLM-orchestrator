import redis
from app.scheduler.policy import RoutingPolicy
from app.queue.enqueue import enqueue_job
from queues.schemas.job import JobCreate
from utils.logger import get_logger

logger = get_logger("routing")


class RoutingPolicyExecutor:
    """
    Wrapper around a specific routing policy.
    Allows swapping or accessing the active policy implementation.
    Orchestrates the submission process: Policy -> Decision -> Enqueue.
    """
    def __init__(self, policy: RoutingPolicy):
        self.active_policy = policy

    def submit(self, job: JobCreate, r: redis.Redis) -> str:
        decision = self.active_policy.submit(job)
        logger.info("job routing decision made", extra={"event": "job_routed",
                                                        "policy": self.active_policy.__class__.__name__})
        return enqueue_job(job, decision, r)
