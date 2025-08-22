
import time
from typing import Optional
from .models import PrintJob, JobStatus
from .queue_manager import QueueManager
from .history_manager import HistoryManager

class JobProcessor:
    """
    Procesador "tick-based" sin hilos: avanza en pasos discretos cuando app.py llama a .tick().
    processing_time: segundos por página
    concurrency: cantidad de trabajos en paralelo (ranuras).
    """
    def __init__(self, concurrency: int = 2, processing_time: float = 0.5):
        self.concurrency = concurrency
        self.processing_time = processing_time
        self.queue = QueueManager()
        self.history = HistoryManager()
        self.slots: list[Optional[PrintJob]] = [None] * concurrency
        self._last_tick = time.time()

    def enqueue(self, job: PrintJob) -> None:
        self.queue.push(job)

    def cancel(self, job_id: str) -> bool:
        # Si está en cola, lo quitamos
        if self.queue.remove(job_id):
            j = PrintJob(id=job_id, owner="", pages=0, priority=9)
            j.status = JobStatus.CANCELLED
            self.history.add(j)
            return True
        # Si está procesándose, marcamos cancelado (se libera el slot)
        for i, j in enumerate(self.slots):
            if j and j.id == job_id:
                j.status = JobStatus.CANCELLED
                j.finished_at = time.time()
                self.history.add(j)
                self.slots[i] = None
                return True
        return False

    def _assign_slots(self):
        for i in range(self.concurrency):
            if self.slots[i] is None:
                j = self.queue.pop()
                if j:
                    j.status = JobStatus.PROCESSING
                    j.started_at = time.time()
                    self.slots[i] = j

    def tick(self):
        """Avanza el procesamiento según el tiempo transcurrido desde el último tick."""
        now = time.time()
        elapsed = now - self._last_tick
        self._last_tick = now

        # Asegurar slots ocupados si hay trabajo
        self._assign_slots()

        for i, job in enumerate(self.slots):
            if job is None:
                continue
            if job.status != JobStatus.PROCESSING:
                continue
            # Avance proporcional al tiempo transcurrido
            pages_done = int(elapsed / self.processing_time)
            if pages_done <= 0:
                continue
            job.processed_pages += pages_done
            if job.processed_pages >= job.pages:
                job.status = JobStatus.COMPLETED
                job.finished_at = time.time()
                self.history.add(job)
                self.slots[i] = None

        # Rellenar slots otra vez si se liberaron
        self._assign_slots()

    def active_jobs(self) -> list[PrintJob]:
        return [j for j in self.slots if j is not None]

    def queued_jobs(self) -> list[PrintJob]:
        return self.queue.peek_all()
