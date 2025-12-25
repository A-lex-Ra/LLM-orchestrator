
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from enum import Enum
import time


class JobPriority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"


class JobCreate(BaseModel):
    """
    API schema for client job submission requests.
    Validates input fields before processing.
    """
    prompt: str
    priority: JobPriority = JobPriority.normal
    required_backend_features: List[str]
    model_id: Optional[str]
    metadata: Dict = Field(default_factory=dict)


class JobInternal(BaseModel):
    """
    Internal job representation used for Redis storage and worker communication.
    Includes status tracking and timestamps.
    """
    id: str
    prompt: str
    priority: JobPriority
    required_backend_features: str
    model_id: Optional[str]
    status: str
    created_at: float
