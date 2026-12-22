"""API endpoints for character management."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.schemas.story_schema import CharacterReference
from apps.api.services import CharacterService

router = APIRouter(prefix="/api/characters", tags=["characters"])


@router.get("", response_model=list[CharacterReference])
def list_characters(db: Session = Depends(get_db)):
    """List all available characters."""
    service = CharacterService(db)

    try:
        characters = service.list_characters()

        return [
            CharacterReference(
                character_id=c.character_id,
                name=c.name,
                description=c.description or "",
                personality=c.personality or "",
                visual_appearance=c.visual_appearance or {},
                voice_identifier=c.voice_identifier or "",
            )
            for c in characters
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch characters: {str(e)}",
        )


@router.get("/initialize", response_model=dict)
def initialize_cast(db: Session = Depends(get_db)):
    """Initialize or fetch Finn universe main cast."""
    service = CharacterService(db)

    try:
        cast = service.get_or_create_cast()

        return {
            "status": "success",
            "characters": [
                {
                    "name": name,
                    "character_id": char.character_id,
                    "description": char.description,
                }
                for name, char in cast.items()
            ],
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize cast: {str(e)}",
        )


@router.get("/{character_id}", response_model=CharacterReference)
def get_character(character_id: str, db: Session = Depends(get_db)):
    """Get specific character by ID."""
    service = CharacterService(db)

    try:
        character = service.get_character_by_id(character_id)
        if not character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Character {character_id} not found",
            )

        return CharacterReference(
            character_id=character.character_id,
            name=character.name,
            description=character.description or "",
            personality=character.personality or "",
            visual_appearance=character.visual_appearance or {},
            voice_identifier=character.voice_identifier or "",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch character: {str(e)}",
        )
