
import heapq
from typing import List, Tuple
from .models import PrintJob

class QueueManager:
    """Cola de prioridad: menor priority primero; en empate, más antiguo primero."""
    def __init__(self) -> None:
        self._heap: List[Tuple[int, float, PrintJob]] = []

    def push(self, job: PrintJob) -> None:
        heapq.heappush(self._heap, (job.priority, job.submitted_at, job))

    def pop(self) -> PrintJob | None:
        if not self._heap:
            return None
        return heapq.heappop(self._heap)[2]

    def peek_all(self) -> list[PrintJob]:
        return [t[2] for t in sorted(self._heap)]
    
    def remove(self, job_id: str) -> bool:
        idx = next((i for i, (_, _, j) in enumerate(self._heap) if j.id == job_id), -1)
        if idx == -1: return False
        self._heap.pop(idx)
        heapq.heapify(self._heap)
        return True

    def __len__(self) -> int:
        return len(self._heap)
