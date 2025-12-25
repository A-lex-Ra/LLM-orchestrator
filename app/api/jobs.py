# app/api/jobs.py

from fastapi import APIRouter, Header

from app.runtime import JobRouterDep, RedisDep
from queues.schemas.job import JobCreate
from queues.redis_client import result_key, idemp_key

router = APIRouter()

IDEMP_TTL = 3600  # Time-to-live for idempotency keys in seconds (1 hour)


@router.post("/jobs")
def submit_job(
    payload: JobCreate,
    job_router: JobRouterDep,
    r: RedisDep,
    idempotency_key: str | None = Header(default=None)
):
    if idempotency_key:
        key = idemp_key(idempotency_key)

        existing_job_id = r.get(key)
        if existing_job_id:
            # Idempotency hit: Client retried the same operation, return the existing job ID.
            return {"job_id": existing_job_id, "deduped": True}

    job_id = job_router.submit(payload, r)

    if idempotency_key:
        r.setex(key, IDEMP_TTL, job_id)

    return {"job_id": job_id, "deduped": False}


@router.get("/jobs/{job_id}/result")
def get_result(job_id: str, r: RedisDep):
    """
    Retrieve the status and result of a job by its ID.
    Returns pending status if the job is not yet completed.
    """
    result = r.get(result_key(job_id))

    if result is None:
        return {"status": "pending"}

    return {"status": "completed", "result": result}
