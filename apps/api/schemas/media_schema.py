"""Pydantic schemas for media generation endpoints."""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class MediaGenerationRequest(BaseModel):
    """Request to generate media for episode."""

    episode_id: str
    generate_shorts: bool = True
    quality_mode: str = Field("mock", pattern="^(mock|economy|hybrid|premium)$")


class MediaFile(BaseModel):
    """Media file reference."""

    path: str
    size_bytes: Optional[int] = None
    duration_seconds: Optional[int] = None
    resolution: Optional[str] = None


class MediaGenerationResponse(BaseModel):
    """Response with generated media."""

    episode_id: str
    main_video: Optional[str] = None
    shorts: list[str] = []
    subtitles: dict[str, str] = {}
    thumbnail: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None


class GenerationStatusResponse(BaseModel):
    """Status of media generation job."""

    episode_id: str
    job_id: Optional[int] = None
    status: str = Field(..., pattern="^(not_started|queued|in_progress|completed|failed)$")
    progress: int = Field(..., ge=0, le=100)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class SubtitleLineRequest(BaseModel):
    """Subtitle line with timing."""

    text: str
    start_seconds: float
    end_seconds: float


class SubtitleGenerationRequest(BaseModel):
    """Request to generate subtitles."""

    episode_id: str
    script: str
    total_duration_seconds: int = 300
    format: str = Field("both", pattern="^(srt|vtt|both)$")


class SubtitleGenerationResponse(BaseModel):
    """Response with generated subtitles."""

    episode_id: str
    srt_path: Optional[str] = None
    vtt_path: Optional[str] = None
    line_count: int


class ThumbnailGenerationRequest(BaseModel):
    """Request to generate thumbnail."""

    episode_id: str
    prompt: str = "Vibrant animated story cover"
    size: str = Field("1280x720", pattern="^\\d+x\\d+$")


class ThumbnailGenerationResponse(BaseModel):
    """Response with generated thumbnail."""

    episode_id: str
    thumbnail_path: str
    size: str


class ShortsGenerationRequest(BaseModel):
    """Request to generate vertical Shorts."""

    episode_id: str
    count: int = Field(2, ge=1, le=10)
    duration_seconds: int = Field(60, ge=15, le=180)


class ShortsGenerationResponse(BaseModel):
    """Response with generated Shorts."""

    episode_id: str
    shorts: list[str]
    total_count: int
