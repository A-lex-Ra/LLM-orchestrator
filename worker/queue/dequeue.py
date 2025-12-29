# worker/queue/dequeue.py
"""
Handles job dequeuing for the worker service.

Design Philosophy:
- Synchronous blocking pop.
- No retry logic in this layer (handled by scheduler).
- No visibility timeouts (currently).

This keeps the system simple and predictable.
"""

from queues.redis_client import queue_key, RedisContainer
from typing import Optional
from utils.logger import get_logger

logger = get_logger(__name__)


def dequeue_job(redis_container: RedisContainer, priority: str, timeout: int = 5) -> Optional[str]:
    """
    Performs a blocking pop operation from the Redis priority queue.
    
    Returns:
        Optional[str]: The job_id if found, or None if the timeout was reached.
    """
    r = redis_container.get_redis()

    item = r.blpop(queue_key(priority), timeout=timeout)
    if item is None:
        return None

    _, job_id = item
    logger.info("job dequeued: %s", job_id, extra={"event": "job_dequeued"})
    return job_id
