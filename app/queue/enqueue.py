# app/queue/enqueue.py
"""
Handles the enqueueing of jobs into Redis.

Responsibilities:
- Generates a unique Job ID.
- Persists job metadata to Redis.
- Pushes the job ID into the appropriate priority queue.
"""

import time
import uuid
import redis
from queues.redis_client import queue_key, job_key
from queues.schemas.job import JobCreate, JobInternal
from utils.logger import get_logger

logger = get_logger("enqueue")


def enqueue_job(payload: JobCreate, queue_name: str, r: redis.Redis) -> str:
    job_id = str(uuid.uuid4())

    job = JobInternal(
        id=job_id,
        prompt=payload.prompt,
        priority=payload.priority,
        required_backend_features=str(payload.required_backend_features),
        model_id=(payload.model_id if payload.model_id else None),
        status="queued",
        created_at=time.time(),
    )
    # Persist job metadata in a Redis hash
    r.hset(job_key(job_id), mapping=job.model_dump())
    logger.info("job created: %s", job_id, extra={"event": "job_created"})

    # Push the job ID to the tail of the priority queue
    r.rpush(queue_key(queue_name), job_id)
    logger.info("job enqueued: %s", job_id, extra={"event": "job_enqueued"})
    return job_id
