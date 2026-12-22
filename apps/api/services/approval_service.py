"""Approval workflow service."""

from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.models import Episode
from apps.api.database import utc_now


class ApprovalService:
    """Manage approval workflow for episodes."""

    # Valid status transitions
    VALID_TRANSITIONS = {
        "MEDIA_READY": ["APPROVAL_PENDING"],
        "APPROVAL_PENDING": ["APPROVED", "REJECTED"],
        "REJECTED": ["APPROVAL_PENDING"],  # Can resubmit
        "APPROVED": ["BUDGET_PENDING"],
        "BUDGET_PENDING": ["BUDGET_APPROVED", "BUDGET_REJECTED"],
        "BUDGET_REJECTED": ["APPROVAL_PENDING"],  # Can resubmit
        "BUDGET_APPROVED": ["PUBLISHING"],
        "PUBLISHING": ["PUBLISHED", "PUBLISH_FAILED"],
        "PUBLISH_FAILED": ["PUBLISHING"],  # Can retry
    }

    def __init__(self, db: Session):
        self.db = db

    def submit_for_approval(
        self,
        episode_id: str,
        user_id: int,
    ) -> dict:
        """Submit episode for approval."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        # Check if current status allows submission
        current_status = episode.status
        if current_status not in self.VALID_TRANSITIONS:
            raise ValueError(f"Invalid status: {current_status}")

        if "APPROVAL_PENDING" not in self.VALID_TRANSITIONS.get(current_status, []):
            raise ValueError(
                f"Cannot submit for approval from status: {current_status}"
            )

        episode.status = "APPROVAL_PENDING"
        episode.updated_at = utc_now()

        # Store approval metadata
        if not episode.metadata_json:
            episode.metadata_json = {}

        submitted_at = datetime.utcnow().isoformat()
        episode.metadata_json["submitted_by_user_id"] = user_id
        episode.metadata_json["submitted_at"] = submitted_at

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
            "submitted_at": submitted_at,
        }

    def approve_episode(
        self,
        episode_id: str,
        reviewer_id: int,
        notes: str = "",
    ) -> dict:
        """Approve episode for publishing."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        if episode.status != "APPROVAL_PENDING":
            raise ValueError(f"Cannot approve from status: {episode.status}")

        episode.status = "APPROVED"
        episode.updated_at = utc_now()

        if not episode.metadata_json:
            episode.metadata_json = {}

        approved_at = datetime.utcnow().isoformat()
        episode.metadata_json["approved_by_user_id"] = reviewer_id
        episode.metadata_json["approved_at"] = approved_at
        if notes:
            episode.metadata_json["approval_notes"] = notes

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
            "approved_at": approved_at,
            "notes": notes,
        }

    def reject_episode(
        self,
        episode_id: str,
        reviewer_id: int,
        reason: str,
    ) -> dict:
        """Reject episode and return to media ready."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        if episode.status != "APPROVAL_PENDING":
            raise ValueError(f"Cannot reject from status: {episode.status}")

        episode.status = "REJECTED"
        episode.updated_at = utc_now()

        if not episode.metadata_json:
            episode.metadata_json = {}

        rejected_at = datetime.utcnow().isoformat()
        episode.metadata_json["rejected_by_user_id"] = reviewer_id
        episode.metadata_json["rejected_at"] = rejected_at
        episode.metadata_json["rejection_reason"] = reason

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
            "rejected_at": rejected_at,
            "reason": reason,
        }

    def mark_budget_approved(
        self,
        episode_id: str,
    ) -> dict:
        """Mark episode as budget approved (cost OK)."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        if episode.status not in ["BUDGET_PENDING", "APPROVED"]:
            raise ValueError(f"Cannot mark budget approved from status: {episode.status}")

        episode.status = "BUDGET_APPROVED"
        episode.updated_at = utc_now()

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
        }

    def mark_publishing(
        self,
        episode_id: str,
    ) -> dict:
        """Mark episode as publishing."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        if episode.status != "BUDGET_APPROVED":
            raise ValueError(f"Cannot publish from status: {episode.status}")

        episode.status = "PUBLISHING"
        episode.updated_at = utc_now()

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
        }

    def mark_published(
        self,
        episode_id: str,
        youtube_video_id: str,
        publish_time: datetime | None = None,
    ) -> dict:
        """Mark episode as published."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        if episode.status != "PUBLISHING":
            raise ValueError(f"Cannot mark published from status: {episode.status}")

        episode.status = "PUBLISHED"
        episode.youtube_video_id = youtube_video_id
        episode.published_at = publish_time or utc_now()
        episode.is_draft = False
        episode.updated_at = utc_now()

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
            "youtube_video_id": youtube_video_id,
            "published_at": episode.published_at,
        }

    def mark_publish_failed(
        self,
        episode_id: str,
        error_message: str,
    ) -> dict:
        """Mark episode publish as failed."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        episode.status = "PUBLISH_FAILED"
        episode.updated_at = utc_now()

        if not episode.metadata_json:
            episode.metadata_json = {}
        episode.metadata_json["publish_error"] = error_message
        episode.metadata_json["publish_failed_at"] = datetime.utcnow().isoformat()

        self.db.commit()

        return {
            "episode_id": episode_id,
            "status": episode.status,
            "error": error_message,
        }

    def get_approval_status(self, episode_id: str) -> dict:
        """Get approval status for episode."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        metadata = episode.metadata_json or {}

        return {
            "episode_id": episode_id,
            "title": episode.title,
            "current_status": episode.status,
            "submitted_by": metadata.get("submitted_by_user_id"),
            "submitted_at": metadata.get("submitted_at"),
            "approved_by": metadata.get("approved_by_user_id"),
            "approved_at": metadata.get("approved_at"),
            "rejected_by": metadata.get("rejected_by_user_id"),
            "rejected_at": metadata.get("rejected_at"),
            "rejection_reason": metadata.get("rejection_reason"),
            "published_at": episode.published_at,
            "youtube_video_id": episode.youtube_video_id,
        }
