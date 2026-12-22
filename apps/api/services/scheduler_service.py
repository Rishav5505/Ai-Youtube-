"""Scheduler service for automated episode generation."""

from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.orm import Session
import uuid

from apps.api.models import Episode, GenerationJob
from apps.api.database import utc_now


class SchedulerService:
    """Manage automated scheduling and job execution."""

    def __init__(self, db: Session):
        self.db = db
        self.lock_key = "toonnova:scheduler:lock"
        self.lock_ttl = 3600  # 1 hour lock

    def get_scheduler_status(self) -> dict:
        """Get current scheduler status."""
        # Count today's runs
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        today_runs = self.db.scalar(
            select(func.count(GenerationJob.id)).filter(
                GenerationJob.job_type == "daily_pipeline",
                GenerationJob.created_at >= today_start,
                GenerationJob.created_at < today_end,
            )
        ) or 0

        # Count pending approvals
        pending_approvals = self.db.scalar(
            select(func.count(Episode.id)).filter_by(status="APPROVAL_PENDING")
        ) or 0

        # Last successful run
        last_run = self.db.scalar(
            select(GenerationJob).filter_by(
                job_type="daily_pipeline",
                status="completed",
            ).order_by(GenerationJob.created_at.desc()).limit(1)
        )

        return {
            "scheduler_enabled": True,
            "scheduled_time": "06:00 IST",
            "last_run": last_run.created_at if last_run else None,
            "last_run_status": last_run.status if last_run else None,
            "today_runs": today_runs,
            "pending_approvals": pending_approvals,
            "next_run": self._calculate_next_run(),
        }

    def _calculate_next_run(self) -> str:
        """Calculate next scheduled run time."""
        now = datetime.utcnow()

        # Assuming IST is UTC+5:30, convert to IST
        ist_offset = timedelta(hours=5, minutes=30)
        now_ist = now + ist_offset

        # Scheduled time is 06:00 IST
        scheduled_hour = 6

        next_run_ist = now_ist.replace(hour=scheduled_hour, minute=0, second=0, microsecond=0)

        # If past scheduled time today, schedule for tomorrow
        if now_ist >= next_run_ist:
            next_run_ist += timedelta(days=1)

        # Convert back to UTC
        next_run_utc = next_run_ist - ist_offset

        return next_run_utc.isoformat()

    def trigger_daily_pipeline(
        self,
        skip_approval: bool = False,
    ) -> dict:
        """Trigger daily episode generation pipeline."""
        # Create generation job
        job = GenerationJob(
            job_id=str(uuid.uuid4()),
            job_type="daily_pipeline",
            status="in_progress",
            provider="mock",
        )
        self.db.add(job)
        self.db.commit()

        try:
            # In production, would:
            # 1. Generate story candidates
            # 2. Select best story
            # 3. Generate media
            # 4. Send for approval (or auto-approve if enabled)
            # 5. Publish if approved

            # For now, mock success
            job.status = "completed"
            job.output = {
                "stories_generated": 10,
                "best_story": "Mock Story",
                "media_ready": True,
                "approval_pending": not skip_approval,
            }

            self.db.commit()

            return {
                "success": True,
                "job_id": job.job_id,
                "status": "completed",
                "output": job.output,
            }

        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            self.db.commit()

            return {
                "success": False,
                "job_id": job.job_id,
                "error": str(e),
            }

    def get_pipeline_history(self, limit: int = 10) -> list[dict]:
        """Get recent pipeline execution history."""
        jobs = self.db.scalars(
            select(GenerationJob)
            .filter_by(job_type="daily_pipeline")
            .order_by(GenerationJob.created_at.desc())
            .limit(limit)
        ).all()

        return [
            {
                "job_id": j.job_id,
                "status": j.status,
                "created_at": j.created_at,
                "completed_at": j.completed_at,
                "error": j.error_message,
            }
            for j in jobs
        ]

    def get_lock(self, key: str) -> bool:
        """Acquire distributed lock (would use Redis in production)."""
        # Mock implementation - just return True
        # In production: use Redis SET NX with TTL
        return True

    def release_lock(self, key: str) -> bool:
        """Release distributed lock."""
        # Mock implementation
        return True

    def is_locked(self, key: str) -> bool:
        """Check if lock is held."""
        # Mock implementation
        return False
