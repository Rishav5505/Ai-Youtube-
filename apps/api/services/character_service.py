"""Character management and reference service."""

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.models import Character


class CharacterService:
    """Manage character references and consistency."""

    def __init__(self, db: Session):
        self.db = db

    def get_or_create_cast(self) -> dict[str, Character]:
        """Get or create Finn universe main characters."""
        cast_data = {
            "Finn": {
                "species": "fox",
                "color": "#fa884e",
                "description": "Curious, brave fox who leads adventures",
                "personality": "adventurous, thoughtful, generous",
                "voice_identifier": "finn_v1",
            },
            "Luna": {
                "species": "owl",
                "color": "#aba4fa",
                "description": "Wise owl who provides guidance and wisdom",
                "personality": "observant, intelligent, supportive",
                "voice_identifier": "luna_v1",
            },
            "Milo": {
                "species": "mouse",
                "color": "#68ded2",
                "description": "Brave mouse friend who shows courage",
                "personality": "loyal, humble, kind-hearted",
                "voice_identifier": "milo_v1",
            },
        }

        cast = {}
        for name, data in cast_data.items():
            char = self.get_or_create_character(name, data)
            cast[name] = char

        return cast

    def get_or_create_character(
        self,
        name: str,
        data: dict,
    ) -> Character:
        """Get existing character or create new one."""
        existing = self.db.scalar(
            select(Character).filter_by(name=name)
        )

        if existing:
            return existing

        character_id = str(uuid.uuid4())

        character = Character(
            character_id=character_id,
            name=name,
            description=data.get("description", ""),
            personality=data.get("personality", ""),
            voice_identifier=data.get("voice_identifier"),
            visual_appearance={
                "species": data.get("species"),
                "color": data.get("color"),
            },
            visual_constraints={},
        )

        self.db.add(character)
        self.db.commit()
        self.db.refresh(character)

        return character

    def list_characters(self) -> list[Character]:
        """List all available characters."""
        return self.db.scalars(select(Character)).all()

    def get_character_by_name(self, name: str) -> Character | None:
        """Get character by name."""
        return self.db.scalar(select(Character).filter_by(name=name))

    def get_character_by_id(self, character_id: str) -> Character | None:
        """Get character by character_id."""
        return self.db.scalar(select(Character).filter_by(character_id=character_id))
