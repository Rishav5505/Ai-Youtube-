"""Audit logging service."""

from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session
import uuid


class AuditService:
    """Log all significant events for compliance and debugging."""

    def __init__(self, db: Session):
        self.db = db
        self.audit_log = []  # Mock audit log in memory

    def log_event(
        self,
        event_type: str,
        user_id: int | None,
        episode_id: str | None,
        action: str,
        details: dict | None = None,
    ) -> dict:
        """Log a system event."""
        event = {
            "id": str(uuid.uuid4()),
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "episode_id": episode_id,
            "action": action,
            "details": details or {},
        }

        # Store in mock audit log
        self.audit_log.append(event)

        # In production would write to database
        return event

    def log_approval(
        self,
        user_id: int,
        episode_id: str,
        notes: str = "",
    ) -> dict:
        """Log approval action."""
        return self.log_event(
            event_type="APPROVAL",
            user_id=user_id,
            episode_id=episode_id,
            action="APPROVED",
            details={"notes": notes},
        )

    def log_rejection(
        self,
        user_id: int,
        episode_id: str,
        reason: str,
    ) -> dict:
        """Log rejection action."""
        return self.log_event(
            event_type="REJECTION",
            user_id=user_id,
            episode_id=episode_id,
            action="REJECTED",
            details={"reason": reason},
        )

    def log_publication(
        self,
        episode_id: str,
        youtube_video_id: str,
    ) -> dict:
        """Log publication action."""
        return self.log_event(
            event_type="PUBLICATION",
            user_id=None,
            episode_id=episode_id,
            action="PUBLISHED",
            details={"youtube_video_id": youtube_video_id},
        )

    def log_generation_started(
        self,
        job_id: str,
        episode_id: str | None = None,
    ) -> dict:
        """Log generation start."""
        return self.log_event(
            event_type="GENERATION",
            user_id=None,
            episode_id=episode_id,
            action="STARTED",
            details={"job_id": job_id},
        )

    def log_generation_completed(
        self,
        job_id: str,
        episode_id: str | None = None,
        cost: float = 0,
    ) -> dict:
        """Log generation completion."""
        return self.log_event(
            event_type="GENERATION",
            user_id=None,
            episode_id=episode_id,
            action="COMPLETED",
            details={"job_id": job_id, "cost": cost},
        )

    def log_generation_failed(
        self,
        job_id: str,
        episode_id: str | None = None,
        error: str = "",
    ) -> dict:
        """Log generation failure."""
        return self.log_event(
            event_type="GENERATION",
            user_id=None,
            episode_id=episode_id,
            action="FAILED",
            details={"job_id": job_id, "error": error},
        )

    def log_budget_exceeded(
        self,
        episode_id: str,
        estimated_cost: float,
        budget_limit: float,
    ) -> dict:
        """Log budget exceeded event."""
        return self.log_event(
            event_type="BUDGET",
            user_id=None,
            episode_id=episode_id,
            action="BUDGET_EXCEEDED",
            details={
                "estimated_cost": estimated_cost,
                "budget_limit": budget_limit,
            },
        )

    def get_audit_log(
        self,
        episode_id: str | None = None,
        user_id: int | None = None,
        limit: int = 100,
    ) -> list[dict]:
        """Get audit log entries."""
        # Mock implementation - filter from in-memory log
        log = self.audit_log

        if episode_id:
            log = [e for e in log if e["episode_id"] == episode_id]

        if user_id:
            log = [e for e in log if e["user_id"] == user_id]

        # Return most recent first, limit results
        return sorted(
            log,
            key=lambda x: x["timestamp"],
            reverse=True,
        )[:limit]

    def get_audit_summary(self) -> dict:
        """Get audit log summary."""
        total_events = len(self.audit_log)

        event_types = {}
        for event in self.audit_log:
            event_type = event["event_type"]
            event_types[event_type] = event_types.get(event_type, 0) + 1

        actions = {}
        for event in self.audit_log:
            action = event["action"]
            actions[action] = actions.get(action, 0) + 1

        return {
            "total_events": total_events,
            "event_types": event_types,
            "actions": actions,
            "first_event": self.audit_log[0]["timestamp"] if self.audit_log else None,
            "last_event": self.audit_log[-1]["timestamp"] if self.audit_log else None,
        }
