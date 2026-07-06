"""Simple in-process research job tracking."""

from dataclasses import dataclass, field
from threading import Lock
from typing import Literal

JobStatus = Literal["queued", "running", "succeeded", "failed"]


@dataclass
class ResearchJob:
    """Small job status object for optional background execution."""

    job_id: str
    status: JobStatus = "queued"
    run_id: str | None = None
    error: str | None = None


@dataclass
class InMemoryJobStore:
    """Thread-safe in-memory job store.

    This keeps the API extension point simple without requiring Redis for local
    demos. Docker can still run the synchronous service reliably.
    """

    _jobs: dict[str, ResearchJob] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock)

    def put(self, job: ResearchJob) -> None:
        with self._lock:
            self._jobs[job.job_id] = job

    def get(self, job_id: str) -> ResearchJob | None:
        with self._lock:
            return self._jobs.get(job_id)
