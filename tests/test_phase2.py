"""Tests for Phase 2: Creative Engine."""

import pytest
from sqlalchemy.orm import Session

from apps.api.models import Episode, Character
from apps.api.services import (
    StoryGenerationService,
    CharacterService,
    StoryboardService,
)


class TestStoryGenerationService:
    """Test story generation service."""

    def test_generate_candidates(self, temp_db: Session):
        """Test story candidate generation."""
        service = StoryGenerationService(temp_db)
        candidates = service.generate_candidates(count=5)

        assert len(candidates) == 5
        assert all("title" in c for c in candidates)
        assert all("synopsis" in c for c in candidates)
        assert all("originality" in c for c in candidates)
        assert all("themes" in c for c in candidates)

    def test_originality_check(self, temp_db: Session):
        """Test originality checking."""
        service = StoryGenerationService(temp_db)

        # Create first episode
        ep1 = service.create_episode_from_story(
            channel_id=1,
            title="The Little Fox and the Lost Moon Lantern",
            synopsis="A story about friendship",
            item="Lost Moon Lantern",
            goal="guide home",
        )
        assert ep1.episode_id is not None

        # Check originality of similar title
        checker = service.checker
        result = checker.is_original("The Little Fox and the Lost Moon Lantern", "test")
        assert not result["is_original"]  # Should NOT be original (already exists)
        assert result["similarity_score"] > 0.9

        # Check originality of different title
        result = checker.is_original("The Big Tiger and the Magic Acorn", "test")
        assert result["is_original"]  # Should be original

    def test_create_episode_from_story(self, temp_db: Session):
        """Test episode creation."""
        service = StoryGenerationService(temp_db)

        episode = service.create_episode_from_story(
            channel_id=1,
            title="Test Story",
            synopsis="Test synopsis",
            item="Magic Item",
            goal="save the day",
            target_audience="kids_6_12",
        )

        assert episode.episode_id is not None
        assert episode.title == "Test Story"
        assert episode.status == "STORY_APPROVED"
        assert episode.is_draft is True

        # Verify persisted
        retrieved = temp_db.query(Episode).filter_by(episode_id=episode.episode_id).first()
        assert retrieved is not None
        assert retrieved.title == "Test Story"

    def test_generate_script(self, temp_db: Session):
        """Test script generation."""
        service = StoryGenerationService(temp_db)

        script = service.generate_script(
            episode_id="test",
            character_names=["Finn", "Luna", "Milo"],
        )

        assert len(script) > 0
        assert "Finn" in script
        assert "Luna" in script
        assert "Milo" in script
        assert "\n" in script  # Has multiple lines


class TestCharacterService:
    """Test character management service."""

    def test_get_or_create_cast(self, temp_db: Session):
        """Test cast initialization."""
        service = CharacterService(temp_db)

        cast = service.get_or_create_cast()

        assert len(cast) == 3
        assert "Finn" in cast
        assert "Luna" in cast
        assert "Milo" in cast

        for name, char in cast.items():
            assert char.character_id is not None
            assert char.name == name
            assert char.visual_appearance is not None

    def test_get_character_by_name(self, temp_db: Session):
        """Test character lookup by name."""
        service = CharacterService(temp_db)
        service.get_or_create_cast()

        char = service.get_character_by_name("Finn")
        assert char is not None
        assert char.name == "Finn"
        assert char.visual_appearance["species"] == "fox"

    def test_list_characters(self, temp_db: Session):
        """Test character listing."""
        service = CharacterService(temp_db)
        service.get_or_create_cast()

        characters = service.list_characters()
        assert len(characters) >= 3

        names = [c.name for c in characters]
        assert "Finn" in names
        assert "Luna" in names
        assert "Milo" in names


class TestStoryboardService:
    """Test storyboard generation."""

    def test_generate_storyboard(self, temp_db: Session):
        """Test storyboard generation."""
        # Create episode first
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test Episode",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        # Generate storyboard
        sb_service = StoryboardService(temp_db)
        scenes = sb_service.generate_storyboard(
            episode_id=episode.episode_id,
            num_scenes=10,
        )

        assert len(scenes) == 10
        assert all(s.sequence_number > 0 for s in scenes)
        assert all(s.action is not None for s in scenes)
        assert all(s.duration_seconds is not None for s in scenes)

    def test_get_storyboard_json(self, temp_db: Session):
        """Test storyboard JSON export."""
        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        sb_service = StoryboardService(temp_db)
        sb_service.generate_storyboard(episode_id=episode.episode_id, num_scenes=5)

        json_data = sb_service.get_storyboard_json(episode.episode_id)

        assert json_data["episode_id"] == episode.episode_id
        assert json_data["title"] == "Test"
        assert json_data["scene_count"] == 5
        assert len(json_data["scenes"]) == 5
