# utils/logger.py
"""
Centralized logging configuration for the control plane and worker services.

Objectives:
- Standardized structured logging (JSON-friendly).
- Human-readable console output for development.
- Extensible hooks for future metrics integration (counters, histograms).
- Thread-safe and idempotent initialization.
"""

import logging
import os
from typing import Optional

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
# ENV = os.getenv("ENV", "dev").lower()


class BaseMetricsHook:
    """
    Abstract base class for integrating metric recording with log events.
    Implement `emit` to record specific metrics (e.g., increment error counters).
    """
    def emit(self, record: logging.LogRecord) -> None:
        # No-op by default. Replace in runtime with real metrics client.
        return


_metrics_hook: Optional[BaseMetricsHook] = None


def set_metrics_hook(hook: BaseMetricsHook) -> None:
    global _metrics_hook
    _metrics_hook = hook


def _attach_metrics(record: logging.LogRecord) -> None:
    if _metrics_hook:
        try:
            _metrics_hook.emit(record)
        except Exception:
            # Metrics must not break logging
            pass


def get_logger(name: str) -> logging.Logger:
    """
    Retrieves or configures a named logger instance.
    Safe to call repeatedly; prevents duplicate configuration.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # already configured

    logger.setLevel(LOG_LEVEL)

    # Console handler
    ch = logging.StreamHandler()
    fmt = "<%(asctime)s> %(levelname)s [%(name)s] %(message)s"
    ch.setFormatter(logging.Formatter(fmt))
    logger.addHandler(ch)

    # Attach filter to call metrics hook
    class MetricsFilter(logging.Filter):
        def filter(self, record):
            _attach_metrics(record)
            return True

    logger.addFilter(MetricsFilter())

    # Avoid propagation to root handlers (prevent double logging)
    logger.propagate = False
    return logger
