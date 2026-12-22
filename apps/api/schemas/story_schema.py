"""Pydantic schemas for story generation and episode endpoints."""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class OriginalityReport(BaseModel):
    """Originality check report."""

    is_original: bool
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    closest_match: Optional[str] = None
    threshold: float


class StoryCandidateResponse(BaseModel):
    """Story candidate for user selection."""

    title: str
    synopsis: str
    item: str
    goal: str
    themes: list[str]
    originality: OriginalityReport


class GenerateStoryRequest(BaseModel):
    """Request to generate story candidates."""

    count: int = Field(10, ge=1, le=50)
    channel_id: int


class GenerateStoryResponse(BaseModel):
    """Response with generated story candidates."""

    candidates: list[StoryCandidateResponse]
    total_count: int


class ApproveStoryRequest(BaseModel):
    """Request to approve a story candidate."""

    channel_id: int
    title: str
    synopsis: str
    item: str
    goal: str
    target_audience: str = "kids_6_12"


class EpisodeStatus(BaseModel):
    """Episode status response."""

    episode_id: str
    title: str
    status: str
    created_at: datetime
    updated_at: datetime


class ApproveStoryResponse(BaseModel):
    """Response after approving story."""

    episode: EpisodeStatus
    next_step: str


class GenerateScriptRequest(BaseModel):
    """Request to generate script for episode."""

    episode_id: str
    character_names: list[str] = Field(default=["Finn", "Luna", "Milo"])


class GenerateScriptResponse(BaseModel):
    """Response with generated script."""

    episode_id: str
    script: str
    character_count: int


class Scene(BaseModel):
    """Scene in storyboard."""

    scene_number: int
    scene_id: str
    image_prompt: str
    action: str
    duration_seconds: int
    camera_angle: str
    emotion: str


class StoryboardResponse(BaseModel):
    """Full storyboard for episode."""

    episode_id: str
    title: str
    total_duration_seconds: int
    scene_count: int
    scenes: list[Scene]


class CharacterReference(BaseModel):
    """Character reference for display."""

    character_id: str
    name: str
    description: str
    personality: str
    visual_appearance: dict
    voice_identifier: str
