"""
FastAPI dependency injection helpers for accessing runtime components.
These functions allow routes to access the initialized singletons.
"""
from __future__ import annotations
from typing import Annotated, TYPE_CHECKING
import redis
from fastapi import Depends

if TYPE_CHECKING:
    from app.scheduler.routing import RoutingPolicyExecutor

from app.runtime.app_runtime import AppRuntime

runtime_instance = AppRuntime()


def get_job_router() -> RoutingPolicyExecutor:
    router = runtime_instance.job_router
    if router is None:
        raise RuntimeError("AppRuntime not initialized: job_router")
    return router


JobRouterDep = Annotated["RoutingPolicyExecutor", Depends(get_job_router)]


def get_redis() -> redis.Redis:
    return runtime_instance.redis_container.get_redis()


RedisDep = Annotated[redis.Redis, Depends(get_redis)]
