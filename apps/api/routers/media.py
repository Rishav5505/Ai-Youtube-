"""API endpoints for media generation."""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.schemas.media_schema import (
    MediaGenerationRequest,
    MediaGenerationResponse,
    GenerationStatusResponse,
    SubtitleGenerationRequest,
    SubtitleGenerationResponse,
    ThumbnailGenerationRequest,
    ThumbnailGenerationResponse,
    ShortsGenerationRequest,
    ShortsGenerationResponse,
)
from apps.api.services import (
    MediaGenerationService,
    SubtitleService,
    ImageService,
    VideoService,
)

router = APIRouter(prefix="/api/episodes", tags=["media"])


@router.post("/{episode_id}/generate-media", response_model=MediaGenerationResponse)
def generate_media(
    episode_id: str,
    request: MediaGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Generate all media (video, shorts, subtitles, thumbnail) for episode."""
    service = MediaGenerationService(db)

    try:
        result = service.generate_episode_media(
            episode_id=episode_id,
            generate_shorts=request.generate_shorts,
        )

        return MediaGenerationResponse(
            episode_id=result["episode_id"],
            main_video=result["main_video"],
            shorts=result["shorts"],
            subtitles=result["subtitles"],
            thumbnail=result["thumbnail"],
            status=result["status"],
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Media generation failed: {str(e)}",
        )


@router.get("/{episode_id}/generation-status", response_model=GenerationStatusResponse)
def get_generation_status(
    episode_id: str,
    db: Session = Depends(get_db),
):
    """Get status of media generation job."""
    service = MediaGenerationService(db)

    try:
        status_data = service.get_generation_status(episode_id)
        return GenerationStatusResponse(**status_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get status: {str(e)}",
        )


@router.post("/{episode_id}/generate-subtitles", response_model=SubtitleGenerationResponse)
def generate_subtitles(
    episode_id: str,
    request: SubtitleGenerationRequest,
    db: Session = Depends(get_db),
):
    """Generate subtitles for episode."""
    from apps.api.models import Episode
    from sqlalchemy import select

    episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Episode {episode_id} not found",
        )

    service = SubtitleService(db)

    try:
        subtitles = service.generate_from_script(
            episode_id=episode_id,
            script=request.script,
            total_duration_seconds=request.total_duration_seconds,
        )

        return SubtitleGenerationResponse(
            episode_id=episode_id,
            srt_path=str(subtitles.get("srt")),
            vtt_path=str(subtitles.get("vtt")),
            line_count=len(request.script.split("\n")),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Subtitle generation failed: {str(e)}",
        )


@router.post("/{episode_id}/generate-thumbnail", response_model=ThumbnailGenerationResponse)
def generate_thumbnail(
    episode_id: str,
    request: ThumbnailGenerationRequest,
    db: Session = Depends(get_db),
):
    """Generate thumbnail for episode."""
    from apps.api.models import Episode
    from sqlalchemy import select

    episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Episode {episode_id} not found",
        )

    service = ImageService(db)

    try:
        # Parse size string "1280x720" -> (1280, 720)
        size_parts = request.size.split("x")
        size = (int(size_parts[0]), int(size_parts[1]))

        thumbnail = service.generate_thumbnail(
            episode_id=episode_id,
            prompt=request.prompt,
            size=size,
        )

        return ThumbnailGenerationResponse(
            episode_id=episode_id,
            thumbnail_path=str(thumbnail),
            size=request.size,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Thumbnail generation failed: {str(e)}",
        )


@router.post("/{episode_id}/generate-shorts", response_model=ShortsGenerationResponse)
def generate_shorts(
    episode_id: str,
    request: ShortsGenerationRequest,
    db: Session = Depends(get_db),
):
    """Generate vertical Shorts from main video."""
    from apps.api.models import Episode
    from pathlib import Path
    from sqlalchemy import select

    episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Episode {episode_id} not found",
        )

    service = VideoService(db)

    try:
        # Assume main video exists
        main_video_path = Path(episode.video_file_path) if episode.video_file_path else None
        if not main_video_path or not main_video_path.exists():
            raise ValueError("Main video must be generated first")

        shorts = service.generate_multiple_shorts(
            episode_id=episode_id,
            video_path=main_video_path,
            count=request.count,
        )

        return ShortsGenerationResponse(
            episode_id=episode_id,
            shorts=[str(s) for s in shorts],
            total_count=len(shorts),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Shorts generation failed: {str(e)}",
        )
