# utils/config.py
"""
Shared configuration constants and helper functions.

Defines default queues and queue name validation/normalization logic.
Future extension: Integrate with environment variable loading or external configuration files.
"""

from enum import Enum
from typing import List


class QueueName(str, Enum):
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


DEFAULT_QUEUES: List[str] = [q.value for q in QueueName]


def is_valid_queue(name: str) -> bool:
    return name in DEFAULT_QUEUES


def normalize_queue(name: str) -> str:
    """
    Normalize different user inputs to canonical queue name.
    Raises ValueError if invalid.
    """
    if not name:
        return QueueName.NORMAL.value
    n = name.strip().lower()
    if n in DEFAULT_QUEUES:
        return n
    raise ValueError(f"Unknown queue name: {name}. Allowed: {DEFAULT_QUEUES}")
