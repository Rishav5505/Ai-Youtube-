"""API endpoints for safety, approval, and publishing."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.schemas.safety_schema import (
    BudgetStatusResponse,
    BudgetCheckRequest,
    BudgetCheckResponse,
    QualityReportResponse,
    SubmitForApprovalRequest,
    SubmitForApprovalResponse,
    ApproveEpisodeRequest,
    ApproveEpisodeResponse,
    RejectEpisodeRequest,
    RejectEpisodeResponse,
    ApprovalStatusResponse,
    UploadToYouTubeRequest,
    UploadToYouTubeResponse,
)
from apps.api.services import (
    BudgetService,
    QualityService,
    ApprovalService,
    YouTubeService,
)

router = APIRouter(prefix="/api", tags=["safety"])


@router.get("/budget/status", response_model=BudgetStatusResponse)
def get_budget_status(db: Session = Depends(get_db)):
    """Get current budget status."""
    service = BudgetService(db)
    return service.get_budget_status()


@router.post("/budget/check", response_model=BudgetCheckResponse)
def check_budget(
    request: BudgetCheckRequest,
    db: Session = Depends(get_db),
):
    """Check if cost can be charged."""
    service = BudgetService(db)
    result = service.check_budget_available(request.estimated_cost_usd)
    return BudgetCheckResponse(**result)


@router.get("/episodes/{episode_id}/quality-report", response_model=QualityReportResponse)
def get_quality_report(
    episode_id: str,
    db: Session = Depends(get_db),
):
    """Get quality report for episode."""
    service = QualityService(db)
    report = service.generate_quality_report(episode_id)
    if not report.get("title"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Episode {episode_id} not found",
        )
    return report


@router.post("/episodes/{episode_id}/submit-approval", response_model=SubmitForApprovalResponse)
def submit_for_approval(
    episode_id: str,
    request: SubmitForApprovalRequest,
    db: Session = Depends(get_db),
):
    """Submit episode for approval."""
    service = ApprovalService(db)
    try:
        result = service.submit_for_approval(episode_id, request.user_id)
        return SubmitForApprovalResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/episodes/{episode_id}/approve", response_model=ApproveEpisodeResponse)
def approve_episode(
    episode_id: str,
    request: ApproveEpisodeRequest,
    db: Session = Depends(get_db),
):
    """Approve episode."""
    service = ApprovalService(db)
    try:
        result = service.approve_episode(
            episode_id,
            request.reviewer_id,
            request.notes or "",
        )
        return ApproveEpisodeResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/episodes/{episode_id}/reject", response_model=RejectEpisodeResponse)
def reject_episode(
    episode_id: str,
    request: RejectEpisodeRequest,
    db: Session = Depends(get_db),
):
    """Reject episode."""
    service = ApprovalService(db)
    try:
        result = service.reject_episode(
            episode_id,
            request.reviewer_id,
            request.reason,
        )
        return RejectEpisodeResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/episodes/{episode_id}/approval-status", response_model=ApprovalStatusResponse)
def get_approval_status(
    episode_id: str,
    db: Session = Depends(get_db),
):
    """Get approval status."""
    service = ApprovalService(db)
    try:
        return service.get_approval_status(episode_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.post("/episodes/{episode_id}/publish-youtube", response_model=UploadToYouTubeResponse)
def publish_to_youtube(
    episode_id: str,
    request: UploadToYouTubeRequest,
    db: Session = Depends(get_db),
):
    """Upload episode to YouTube."""
    from apps.api.models import Episode
    from pathlib import Path
    from sqlalchemy import select

    episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Episode {episode_id} not found",
        )

    service = YouTubeService(db)

    # Verify credentials
    creds = service.validate_credentials()
    if not creds.get("valid"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="YouTube credentials not configured",
        )

    # Prepare upload
    prep = service.prepare_upload(episode)
    if not prep.get("ready"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Episode not ready: {prep.get('errors')}",
        )

    try:
        result = service.upload_private_video(
            episode_id=episode_id,
            video_path=Path(prep["video_path"]),
            title=prep["title"],
            description=prep["description"],
            thumbnail_path=Path(prep.get("thumbnail_path")) if prep.get("thumbnail_path") else None,
        )

        # Update episode with video ID
        if result.get("success"):
            episode.youtube_video_id = result.get("video_id")
            episode.status = "PUBLISHED"
            db.commit()

        return UploadToYouTubeResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )
