"""API endpoints for story generation and episode management."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.schemas.story_schema import (
    GenerateStoryRequest,
    GenerateStoryResponse,
    StoryCandidateResponse,
    ApproveStoryRequest,
    ApproveStoryResponse,
    EpisodeStatus,
    GenerateScriptRequest,
    GenerateScriptResponse,
    StoryboardResponse,
    CharacterReference,
)
from apps.api.services import (
    StoryGenerationService,
    CharacterService,
    StoryboardService,
)

router = APIRouter(prefix="/api/stories", tags=["stories"])


@router.post("/generate", response_model=GenerateStoryResponse)
def generate_story_candidates(
    request: GenerateStoryRequest,
    db: Session = Depends(get_db),
):
    """Generate story candidates for review."""
    service = StoryGenerationService(db)

    try:
        candidates = service.generate_candidates(count=request.count)

        return GenerateStoryResponse(
            candidates=[
                StoryCandidateResponse(
                    title=c["title"],
                    synopsis=c["synopsis"],
                    item=c["item"],
                    goal=c["goal"],
                    themes=c["themes"],
                    originality=c["originality"],
                )
                for c in candidates
            ],
            total_count=len(candidates),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Story generation failed: {str(e)}",
        )


@router.post("/approve", response_model=ApproveStoryResponse)
def approve_story(
    request: ApproveStoryRequest,
    db: Session = Depends(get_db),
):
    """Approve a story candidate and create episode."""
    service = StoryGenerationService(db)

    try:
        episode = service.create_episode_from_story(
            channel_id=request.channel_id,
            title=request.title,
            synopsis=request.synopsis,
            item=request.item,
            goal=request.goal,
            target_audience=request.target_audience,
        )

        return ApproveStoryResponse(
            episode=EpisodeStatus(
                episode_id=episode.episode_id,
                title=episode.title,
                status=episode.status,
                created_at=episode.created_at,
                updated_at=episode.updated_at,
            ),
            next_step="generate_script",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to approve story: {str(e)}",
        )


@router.post("/episodes/{episode_id}/script", response_model=GenerateScriptResponse)
def generate_episode_script(
    episode_id: str,
    request: GenerateScriptRequest,
    db: Session = Depends(get_db),
):
    """Generate dialogue script for episode."""
    service = StoryGenerationService(db)

    try:
        script = service.generate_script(
            episode_id=episode_id,
            character_names=request.character_names,
        )

        # Update episode with script
        from apps.api.models import Episode
        from sqlalchemy import select
        episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
        if not episode:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Episode {episode_id} not found",
            )

        episode.script = script
        episode.status = "SCRIPT_READY"
        db.commit()

        return GenerateScriptResponse(
            episode_id=episode_id,
            script=script,
            character_count=len(request.character_names),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Script generation failed: {str(e)}",
        )


@router.post("/episodes/{episode_id}/storyboard", response_model=StoryboardResponse)
def generate_episode_storyboard(
    episode_id: str,
    db: Session = Depends(get_db),
):
    """Generate storyboard scenes for episode."""
    service = StoryboardService(db)

    try:
        from apps.api.models import Episode
        from sqlalchemy import select

        episode = db.scalar(select(Episode).filter_by(episode_id=episode_id))
        if not episode:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Episode {episode_id} not found",
            )

        service.generate_storyboard(episode_id, num_scenes=20)
        episode.status = "STORYBOARD_READY"
        db.commit()

        return service.get_storyboard_json(episode_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Storyboard generation failed: {str(e)}",
        )


@router.get("/episodes/{episode_id}/storyboard", response_model=StoryboardResponse)
def get_episode_storyboard(
    episode_id: str,
    db: Session = Depends(get_db),
):
    """Fetch storyboard for episode."""
    service = StoryboardService(db)

    try:
        return service.get_storyboard_json(episode_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch storyboard: {str(e)}",
        )
