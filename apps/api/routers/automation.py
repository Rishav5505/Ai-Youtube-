"""API endpoints for automation and notifications."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.services import (
    SchedulerService,
    NotificationService,
    AuditService,
    AnalyticsService,
)

router = APIRouter(prefix="/api", tags=["automation"])


@router.get("/scheduler/status")
def get_scheduler_status(db: Session = Depends(get_db)):
    """Get scheduler health and next run time."""
    service = SchedulerService(db)
    return service.get_scheduler_status()


@router.post("/scheduler/trigger")
def trigger_pipeline(db: Session = Depends(get_db)):
    """Manually trigger daily pipeline."""
    service = SchedulerService(db)
    return service.trigger_daily_pipeline()


@router.get("/scheduler/history")
def get_pipeline_history(limit: int = 10, db: Session = Depends(get_db)):
    """Get recent pipeline execution history."""
    service = SchedulerService(db)
    return {"history": service.get_pipeline_history(limit)}


@router.get("/notifications/preferences")
def get_notification_preferences(user_id: int, db: Session = Depends(get_db)):
    """Get user's notification preferences."""
    service = NotificationService(db)
    return service.get_notification_preferences(user_id)


@router.post("/notifications/preferences")
def set_notification_preferences(user_id: int, preferences: dict, db: Session = Depends(get_db)):
    """Update notification preferences."""
    service = NotificationService(db)
    return service.set_notification_preferences(user_id, preferences)


@router.get("/audit-log")
def get_audit_log(
    episode_id: str | None = None,
    user_id: int | None = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Get audit log entries."""
    service = AuditService(db)
    return {"audit_log": service.get_audit_log(episode_id, user_id, limit)}


@router.get("/audit-log/summary")
def get_audit_summary(db: Session = Depends(get_db)):
    """Get audit log summary."""
    service = AuditService(db)
    return service.get_audit_summary()


@router.get("/analytics/dashboard")
def get_analytics_dashboard(db: Session = Depends(get_db)):
    """Get performance analytics dashboard."""
    service = AnalyticsService(db)
    return service.get_performance_report()


@router.get("/analytics/channel")
def get_channel_analytics(days: int = 30, db: Session = Depends(get_db)):
    """Get channel-wide analytics."""
    service = AnalyticsService(db)
    return service.get_channel_analytics(days)


@router.get("/analytics/video/{video_id}")
def get_video_analytics(video_id: str, db: Session = Depends(get_db)):
    """Get analytics for specific video."""
    service = AnalyticsService(db)
    return service.get_video_analytics(video_id)


@router.post("/analytics/sync")
def sync_analytics(youtube_video_id: str, db: Session = Depends(get_db)):
    """Manually sync YouTube analytics."""
    service = AnalyticsService(db)
    return service.sync_youtube_analytics(youtube_video_id)
