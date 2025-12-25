"""
Manages the application's runtime state.
Holds long-lived singletons (like the job router and Redis connection) initialized at startup.
"""
from __future__ import annotations
from typing import Optional, Annotated

import redis
from fastapi import Depends

from app.scheduler.routing import RoutingPolicyExecutor
from queues.redis_client import RedisContainer


class AppRuntime:
    def __init__(self):
        self._job_router: Optional[RoutingPolicyExecutor] = None
        self._redis_c: Optional[RedisContainer] = None

    def init_job_router(self, job_router: RoutingPolicyExecutor):
        self._job_router = job_router

    def init_redis_container(self, redis_c: RedisContainer):
        self._redis_c = redis_c

    @property
    def job_router(self):
        return self._job_router

    @property
    def redis_container(self):
        return self._redis_c
