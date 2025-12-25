# app/api/health.py

from fastapi import APIRouter
from app.runtime import RedisDep

router = APIRouter()


@router.get("/health")
def health(r: RedisDep):
    """
    Perform a health check to verify the service is running and can connect to dependencies (Redis).
    """
    r.ping()
    return {"status": "ok"}
