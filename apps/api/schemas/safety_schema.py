"""Pydantic schemas for safety and publishing endpoints."""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class BudgetLimitResponse(BaseModel):
    """Budget limit for a time period."""

    spent: float
    limit: float
    remaining: Optional[float] = None
    enabled: bool


class BudgetStatusResponse(BaseModel):
    """Current budget status."""

    daily: BudgetLimitResponse
    monthly: BudgetLimitResponse
    episode_limit: float


class BudgetCheckRequest(BaseModel):
    """Request to check if cost can be charged."""

    estimated_cost_usd: float = Field(..., ge=0)


class BudgetCheckResponse(BaseModel):
    """Response to budget check."""

    allowed: bool
    reason: str
    current_daily: float
    current_monthly: float
    daily_limit: float
    monthly_limit: float


class VideoValidationResult(BaseModel):
    """Video validation result."""

    valid: bool
    errors: list[str] = []
    warnings: list[str] = []
    codec: Optional[str] = None
    resolution: Optional[str] = None
    duration_seconds: Optional[float] = None
    file_size_mb: Optional[float] = None


class QualityReportResponse(BaseModel):
    """Full quality report for episode."""

    episode_id: str
    title: str
    video: Optional[VideoValidationResult] = None
    thumbnail: Optional[dict] = None
    overall_valid: bool


class SubmitForApprovalRequest(BaseModel):
    """Submit episode for approval."""

    episode_id: str
    user_id: int


class SubmitForApprovalResponse(BaseModel):
    """Approval submission response."""

    episode_id: str
    status: str
    submitted_at: str


class ApproveEpisodeRequest(BaseModel):
    """Approve episode."""

    episode_id: str
    reviewer_id: int
    notes: Optional[str] = None


class ApproveEpisodeResponse(BaseModel):
    """Approval response."""

    episode_id: str
    status: str
    approved_at: str
    notes: Optional[str] = None


class RejectEpisodeRequest(BaseModel):
    """Reject episode."""

    episode_id: str
    reviewer_id: int
    reason: str


class RejectEpisodeResponse(BaseModel):
    """Rejection response."""

    episode_id: str
    status: str
    rejected_at: str
    reason: str


class ApprovalStatusResponse(BaseModel):
    """Approval status for episode."""

    episode_id: str
    title: str
    current_status: str
    submitted_by: Optional[int] = None
    submitted_at: Optional[str] = None
    approved_by: Optional[int] = None
    approved_at: Optional[str] = None
    rejected_by: Optional[int] = None
    rejected_at: Optional[str] = None
    rejection_reason: Optional[str] = None
    published_at: Optional[datetime] = None
    youtube_video_id: Optional[str] = None


class UploadToYouTubeRequest(BaseModel):
    """Request to upload to YouTube."""

    episode_id: str
    publish_at: Optional[datetime] = None


class UploadToYouTubeResponse(BaseModel):
    """YouTube upload response."""

    success: bool
    video_id: Optional[str] = None
    url: Optional[str] = None
    privacy_status: str
    error: Optional[str] = None
