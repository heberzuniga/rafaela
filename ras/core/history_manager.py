
from typing import List
from .models import PrintJob, JobStatus

class HistoryManager:
    def __init__(self) -> None:
        self._done: List[PrintJob] = []
        self._cancelled: List[PrintJob] = []

    @property
    def done(self) -> List[PrintJob]:
        return list(self._done)

    @property
    def cancelled(self) -> List[PrintJob]:
        return list(self._cancelled)

    def add(self, job: PrintJob) -> None:
        if job.status == JobStatus.COMPLETED:
            self._done.append(job)
        elif job.status == JobStatus.CANCELLED:
            self._cancelled.append(job)
