# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import jobs, health
from app.scheduler.straightforward_routing_policy import StraightforwardRoutingPolicy
from app.scheduler.routing import RoutingPolicyExecutor
from queues.redis_client import RedisContainer
from contextlib import asynccontextmanager
from app.runtime import runtime_instance, get_redis
from utils.logger import get_logger
from utils.observability.otel import init_metrics as init_otel_metrics
from app.observability.metrics import init_metrics
from utils.observability.tracing import init_tracer

log = get_logger(__name__)

init_otel_metrics("control-plane")
init_tracer("control-plane")

@asynccontextmanager
async def lifespan(app: FastAPI):
    runtime_instance.init_job_router(job_router=RoutingPolicyExecutor(StraightforwardRoutingPolicy()))
    redis_c = RedisContainer()
    redis_c.init_redis_from_env()
    runtime_instance.init_redis_container(redis_c=redis_c)
    init_metrics("control-plane", get_redis())
    log.info("service started", extra={"service": "control-plane"})
    yield
    if runtime_instance.redis_container:
        runtime_instance.redis_container.close_redis()
    log.info("service finished", extra={"service": "control-plane"})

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
