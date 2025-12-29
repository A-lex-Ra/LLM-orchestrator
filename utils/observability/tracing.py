from opentelemetry import trace
from opentelemetry.trace import Tracer

_tracer: Tracer | None = None


def init_tracer(service_name: str) -> Tracer:
    """
    Initialize tracer.
    Safe to call once at startup.
    """
    global _tracer
    _tracer = trace.get_tracer(service_name)
    return _tracer


def get_tracer() -> Tracer:
    if _tracer is None:
        raise RuntimeError("Tracer not initialized")
    return _tracer
