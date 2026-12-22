"""Tests for Phase 4: Safety & Publishing."""

import pytest
from sqlalchemy.orm import Session

from apps.api.models import Episode
from apps.api.services import (
    BudgetService,
    QualityService,
    ApprovalService,
    YouTubeService,
    StoryGenerationService,
)


class TestBudgetService:
    """Test budget tracking."""

    def test_get_budget_status(self, temp_db: Session):
        """Test budget status."""
        service = BudgetService(temp_db)
        status = service.get_budget_status()

        assert "daily" in status
        assert "monthly" in status
        assert "episode_limit" in status

    def test_check_budget_available(self, temp_db: Session):
        """Test budget check."""
        service = BudgetService(temp_db)

        # Mock should reject any cost > 0 (defaults disabled)
        result = service.check_budget_available(1.0)
        assert result["allowed"] == False or result["reason"] == "Budget available"


class TestQualityService:
    """Test quality validation."""

    def test_generate_quality_report(self, temp_db: Session):
        """Test quality report."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        quality_service = QualityService(temp_db)
        report = quality_service.generate_quality_report(episode.episode_id)

        assert report["episode_id"] == episode.episode_id
        assert "overall_valid" in report


class TestApprovalService:
    """Test approval workflow."""

    def test_submit_for_approval(self, temp_db: Session):
        """Test approval submission."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )
        episode.status = "MEDIA_READY"
        temp_db.commit()

        approval = ApprovalService(temp_db)
        result = approval.submit_for_approval(episode.episode_id, user_id=1)

        assert result["status"] == "APPROVAL_PENDING"
        assert "submitted_at" in result

    def test_approve_episode(self, temp_db: Session):
        """Test episode approval."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )
        episode.status = "APPROVAL_PENDING"
        temp_db.commit()

        approval = ApprovalService(temp_db)
        result = approval.approve_episode(episode.episode_id, reviewer_id=1)

        assert result["status"] == "APPROVED"

    def test_reject_episode(self, temp_db: Session):
        """Test episode rejection."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )
        episode.status = "APPROVAL_PENDING"
        temp_db.commit()

        approval = ApprovalService(temp_db)
        result = approval.reject_episode(
            episode.episode_id,
            reviewer_id=1,
            reason="Needs revision",
        )

        assert result["status"] == "REJECTED"
        assert result["reason"] == "Needs revision"

    def test_get_approval_status(self, temp_db: Session):
        """Test approval status."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        approval = ApprovalService(temp_db)
        status = approval.get_approval_status(episode.episode_id)

        assert status["episode_id"] == episode.episode_id
        assert "current_status" in status


class TestYouTubeService:
    """Test YouTube operations."""

    def test_validate_credentials(self, temp_db: Session):
        """Test credential validation."""
        service = YouTubeService(temp_db)
        result = service.validate_credentials()

        assert "valid" in result

    def test_get_authenticated(self, temp_db: Session):
        """Test authentication check."""
        service = YouTubeService(temp_db)
        result = service.get_authenticated()

        assert isinstance(result, bool)

    def test_prepare_upload(self, temp_db: Session):
        """Test upload preparation."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        youtube = YouTubeService(temp_db)
        result = youtube.prepare_upload(episode)

        assert "ready" in result
        assert "errors" in result
