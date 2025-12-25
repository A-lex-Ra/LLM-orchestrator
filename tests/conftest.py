# tests/conftest.py
import os
import pytest
from testcontainers.redis import RedisContainer


@pytest.fixture(scope="session")
def redis_url():
    """
    Provides a Redis URL.
    Uses external Redis if REDIS_URL is set,
    otherwise spins up a containerized Redis.
    """
    external = os.getenv("REDIS_URL")

    if external:
        yield external
        return

    with RedisContainer("redis:7.2") as redis:
        host = redis.get_container_host_ip()
        port = redis.get_exposed_port(6379)
        url = f"redis://{host}:{port}/0"
        yield url
