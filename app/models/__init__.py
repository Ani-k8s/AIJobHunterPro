"""Domain ORM Models Package."""

from app.models.job_application import JobApplicationRecord
from app.models.resume_history import GeneratedResumeRecord
from app.models.scheduled_task import ScheduledTaskRecord

__all__ = ["GeneratedResumeRecord", "JobApplicationRecord", "ScheduledTaskRecord"]
