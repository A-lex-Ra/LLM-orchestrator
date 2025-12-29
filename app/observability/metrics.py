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
jobs_created = None
jobs_enqueued = None

queue_depth = None
routing_decisions = None


def inc_routing_decisions(policy: str, backend: str):
    if routing_decisions:
        routing_decisions.add(
            1,
            {"policy": policy, "backend": backend},
        )


def init_metrics(service_name: str, r: redis.Redis):
    """
    Initialize metric instruments.
    Must be called once at startup.
    """
    global _meter
    global jobs_created, jobs_enqueued
    global queue_depth, routing_decisions

    _meter = metrics.get_meter(service_name)

    jobs_created = _meter.create_counter(
        "jobs_created_total",
        description="Total number of jobs created",
    )

    jobs_enqueued = _meter.create_counter(
        "jobs_enqueued_total",
        description="Total number of jobs enqueued",
    )

    def observe_queue_depth(*args):
        return [Observation(r.llen("jobs"))]

    queue_depth = _meter.create_observable_gauge(
        "queue_depth",
        description="Current queue depth",
        callbacks=[observe_queue_depth],
    )

    routing_decisions = _meter.create_counter(
        "routing_decisions_total",
        description="Routing decisions by policy and backend",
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
                if event == "job_created" and jobs_created:
                    jobs_created.add(1)

                elif event == "job_enqueued" and jobs_enqueued:
                    jobs_enqueued.add(1)

                # Routing events
                elif event == "job_routed":
                    policy = getattr(record, "policy", "unknown")
                    backend = getattr(record, "backend", "unknown")
                    inc_routing_decisions(policy=policy, backend=backend)

            except Exception:
                # Metrics must never interfere with application logic
                return

    # Register metrics hook globally for logging subsystem
    from utils.logger import set_metrics_hook
    set_metrics_hook(MetricsHook())



