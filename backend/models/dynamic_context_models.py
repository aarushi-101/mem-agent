from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime

class ProcessingStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ContextType(Enum):
    FILE = "file"
    URL = "url"
    GITHUB = "github"
    TEXT = "text"

class DynamicContext(BaseModel):
    id: str
    type: ContextType
    content: str
    metadata: Dict[str, Any] = {}
    status: ProcessingStatus = ProcessingStatus.PENDING
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()

class ProcessingResult(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
