"""
Module for handling application metrics and monitoring.
Currently empty, reserved for future implementation.
"""
from typing import Optional

import redis
from opentelemetry import metrics
from opentelemetry.metrics import Observation

from utils.logger import BaseMetricsHook

_meter = None

# Public instruments
jobs_dequeued = None
jobs_completed = None
jobs_failed = None
job_latency = None


def inc_jobs_failed(policy: str, backend: str, reason: str | None = None):
    if jobs_failed:
        jobs_failed.add(
            1,
            {
                "policy": policy,
                "backend": backend,
                **({"reason": reason} if reason else {}),
            },
        )


def record_job_latency(seconds: float):
    if job_latency:
        job_latency.record(seconds)


def init_metrics(service_name: str, r: redis.Redis):
    """
    Initialize metric instruments.
    Must be called once at startup.
    """
    global _meter
    global jobs_dequeued, jobs_completed, jobs_failed
    global job_latency

    _meter = metrics.get_meter(service_name)

    jobs_dequeued = _meter.create_counter(
        "jobs_dequeued_total",
        description="Total number of jobs dequeued",
    )

    jobs_completed = _meter.create_counter(
        "jobs_completed_total",
        description="Total number of jobs completed",
    )

    jobs_failed = _meter.create_counter(
        "jobs_failed_total",
        description="Total number of jobs failed",
    )

    job_latency = _meter.create_histogram(
        "job_latency_seconds",
        unit="s",
        description="End-to-end job latency",
    )

    class MetricsHook(BaseMetricsHook):
        def emit(self, record) -> None:
            """
            Translate selected structured log events into metrics.
            Never raise an error.
            """
            try:
                event = getattr(record, "event", None)
                if not isinstance(event, str):
                    return

                # Job lifecycle events
                if event == "job_dequeued" and jobs_dequeued:
                    jobs_dequeued.add(1)

                elif event == "job_completed" and jobs_completed:
                    jobs_completed.add(1)
                    record_job_latency(getattr(record, "latency", None))

                elif event == "job_failed":
                    policy = getattr(record, "policy", "unknown")
                    backend = getattr(record, "backend", "unknown")
                    reason = getattr(record, "reason", None)
                    inc_jobs_failed(policy=policy, backend=backend, reason=reason)

            except Exception:
                # Metrics must never interfere with application logic
                return

    # Register metrics hook globally for logging subsystem
    from utils.logger import set_metrics_hook
    set_metrics_hook(MetricsHook())
