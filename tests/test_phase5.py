"""Tests for Phase 5: Automation & Notifications."""

import pytest
from sqlalchemy.orm import Session

from apps.api.services import (
    SchedulerService,
    NotificationService,
    AuditService,
    AnalyticsService,
)


class TestSchedulerService:
    """Test scheduler."""

    def test_get_scheduler_status(self, temp_db: Session):
        """Test scheduler status."""
        service = SchedulerService(temp_db)
        status = service.get_scheduler_status()

        assert "scheduler_enabled" in status
        assert "scheduled_time" in status
        assert "next_run" in status

    def test_trigger_pipeline(self, temp_db: Session):
        """Test manual pipeline trigger."""
        service = SchedulerService(temp_db)
        result = service.trigger_daily_pipeline()

        assert result["success"] == True
        assert result["job_id"] is not None


class TestNotificationService:
    """Test notifications."""

    def test_send_email(self, temp_db: Session):
        """Test email sending."""
        service = NotificationService(temp_db)
        result = service.send_email(
            recipient="admin@example.com",
            subject="Test",
            body="Test message",
        )

        assert result["success"] == True
        assert result["notification_type"] == "email"

    def test_send_telegram(self, temp_db: Session):
        """Test Telegram sending."""
        service = NotificationService(temp_db)
        result = service.send_telegram_message(
            chat_id="123456",
            message="Test notification",
        )

        assert result["success"] == True
        assert result["notification_type"] == "telegram"

    def test_get_preferences(self, temp_db: Session):
        """Test getting notification preferences."""
        service = NotificationService(temp_db)
        prefs = service.get_notification_preferences(user_id=1)

        assert prefs["user_id"] == 1
        assert "email_enabled" in prefs


class TestAuditService:
    """Test audit logging."""

    def test_log_approval(self, temp_db: Session):
        """Test logging approval."""
        service = AuditService(temp_db)
        event = service.log_approval(user_id=1, episode_id="ep_123", notes="Looks good")

        assert event["event_type"] == "APPROVAL"
        assert event["action"] == "APPROVED"
        assert event["user_id"] == 1

    def test_log_publication(self, temp_db: Session):
        """Test logging publication."""
        service = AuditService(temp_db)
        event = service.log_publication(episode_id="ep_123", youtube_video_id="vid_xyz")

        assert event["event_type"] == "PUBLICATION"
        assert event["action"] == "PUBLISHED"

    def test_get_audit_log(self, temp_db: Session):
        """Test retrieving audit log."""
        service = AuditService(temp_db)

        # Log some events
        service.log_approval(user_id=1, episode_id="ep_123")
        service.log_publication(episode_id="ep_123", youtube_video_id="vid_xyz")

        # Retrieve log
        log = service.get_audit_log(episode_id="ep_123")

        assert len(log) >= 2

    def test_audit_summary(self, temp_db: Session):
        """Test audit summary."""
        service = AuditService(temp_db)

        service.log_approval(user_id=1, episode_id="ep_123")
        service.log_publication(episode_id="ep_123", youtube_video_id="vid_xyz")

        summary = service.get_audit_summary()

        assert summary["total_events"] >= 2
        assert "event_types" in summary


class TestAnalyticsService:
    """Test analytics."""

    def test_sync_youtube_analytics(self, temp_db: Session):
        """Test syncing YouTube metrics."""
        service = AnalyticsService(temp_db)
        metrics = service.sync_youtube_analytics("vid_123", episode_id="ep_123")

        assert metrics["video_id"] == "vid_123"
        assert "views" in metrics
        assert "likes" in metrics

    def test_get_video_analytics(self, temp_db: Session):
        """Test getting video analytics."""
        service = AnalyticsService(temp_db)

        # Sync first
        service.sync_youtube_analytics("vid_123")

        # Get analytics
        analytics = service.get_video_analytics("vid_123")

        assert analytics["video_id"] == "vid_123"

    def test_get_channel_analytics(self, temp_db: Session):
        """Test getting channel analytics."""
        service = AnalyticsService(temp_db)

        # Sync some videos
        service.sync_youtube_analytics("vid_123")
        service.sync_youtube_analytics("vid_456")

        # Get channel analytics
        analytics = service.get_channel_analytics()

        assert analytics["total_videos"] == 2
        assert "total_views" in analytics

    def test_get_performance_report(self, temp_db: Session):
        """Test performance report."""
        service = AnalyticsService(temp_db)

        service.sync_youtube_analytics("vid_123")

        report = service.get_performance_report()

        assert "channel_analytics" in report
        assert "top_videos" in report
        assert "trends" in report
        assert "recommendations" in report
