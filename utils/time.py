# utils/time.py
"""
Utility functions for time manipulation, including timestamps, deadlines, and formatting.
Design constraints: pure functions, using naive UNIX epoch seconds for Redis compatibility.
"""

import time
from typing import Optional


def now_ts() -> float:
    """Current time as UNIX epoch seconds (float)."""
    return time.time()


def now_ms() -> int:
    """Current time in milliseconds."""
    return int(time.time() * 1000)


def deadline_from_now_secs(seconds: int) -> float:
    """Return UNIX epoch seconds for deadline `seconds` from now."""
    return now_ts() + float(seconds)


def seconds_until(deadline_ts: Optional[float]) -> Optional[float]:
    """Return seconds remaining until `deadline_ts`, or None if no deadline."""
    if deadline_ts is None:
        return None
    return max(0.0, deadline_ts - now_ts())


def format_iso(ts: Optional[float]) -> Optional[str]:
    """Human-friendly ISO format for logs (UTC)."""
    if ts is None:
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
