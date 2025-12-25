# queues/redis_client.py
"""
Provides a production-grade Redis client integration with connection pooling and lifecycle management.

Responsibilities:
- Explicit connection pool management.
- FastAPI lifecycle integration.
- Safe dependency injection.
"""

import os
import redis
from typing import Optional

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")


class RedisContainer:

    def __init__(self):
        self._redis: Optional[redis.Redis] = None

    def init_redis_from_env(self):
        """
        Initialize Redis client with explicit connection pool.

        Called once on process startup.
        """

        pool = redis.ConnectionPool.from_url(
            REDIS_URL,
            max_connections=50,  # production-safe default
            decode_responses=True,
            socket_keepalive=True,
        )

        self._redis = redis.Redis(connection_pool=pool)

        # Verify connection connectivity immediately on startup
        self._redis.ping()

    def close_redis(self) -> None:
        """
        Gracefully close Redis connections.

        Called on FastAPI shutdown.
        """
        if self._redis is not None:
            self._redis.close()
            self._redis = None

    def get_redis(self) -> redis.Redis:
        """
        Dependency accessor.

        Redis client is:
        - thread-safe
        - pooled
        - lifecycle-managed
        """
        if self._redis is None:
            raise RuntimeError("Redis not initialized")
        return self._redis


# ---------- Key helpers ----------

def queue_key(priority: str) -> str:
    return f"uxai:queue:{priority}"


def job_key(job_id: str) -> str:
    return f"uxai:job:{job_id}"


def result_key(job_id: str) -> str:
    return f"uxai:result:{job_id}"


def idemp_key(key: str) -> str:
    return f"uxai:idemp:{key}"
