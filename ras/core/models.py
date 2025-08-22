
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import time
import uuid

class JobStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

@dataclass
class PrintJob:
    id: str
    owner: str
    pages: int
    priority: int  # menor número = mayor prioridad (0 alta, 10 baja)
    submitted_at: float = field(default_factory=lambda: time.time())
    started_at: Optional[float] = None
    finished_at: Optional[float] = None
    status: JobStatus = JobStatus.PENDING
    processed_pages: int = 0

    @staticmethod
    def new(owner: str, pages: int, priority: int) -> "PrintJob":
        return PrintJob(
            id=str(uuid.uuid4())[:8],
            owner=owner,
            pages=pages,
            priority=priority,
        )
