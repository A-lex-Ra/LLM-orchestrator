# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import jobs, health
from app.scheduler.straightforward_routing_policy import StraightforwardRoutingPolicy
from app.scheduler.routing import RoutingPolicyExecutor
from queues.redis_client import RedisContainer
from contextlib import asynccontextmanager
from app.runtime import runtime_instance


@asynccontextmanager
async def lifespan(app: FastAPI):
    runtime_instance.init_job_router(job_router=RoutingPolicyExecutor(StraightforwardRoutingPolicy()))
    redis_c = RedisContainer()
    redis_c.init_redis_from_env()
    runtime_instance.init_redis_container(redis_c=redis_c)
    yield
    if runtime_instance.redis_container:
        runtime_instance.redis_container.close_redis()


app = FastAPI(
    title="LLM Inference Orchestrator",
    description="Control plane for cost-aware heterogeneous inference",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(jobs.router)
app.include_router(health.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Allow requests from the Next.js development frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
