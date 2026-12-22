"""Tests for Phase 3: Media Pipeline."""

import pytest
from pathlib import Path
from sqlalchemy.orm import Session

from apps.api.models import Episode
from apps.api.services import (
    ImageService,
    AudioService,
    VideoService,
    SubtitleService,
    MediaGenerationService,
)


class TestImageService:
    """Test image generation service."""

    def test_generate_scene_image(self, temp_db: Session):
        """Test scene image generation."""
        service = ImageService(temp_db)

        image_path = service.generate_scene_image(
            episode_id="test_episode",
            scene_number=1,
            prompt="A forest scene with a magical lantern",
        )

        assert image_path.exists()
        assert image_path.suffix == ".png"
        assert "scene_001" in image_path.name

    def test_generate_thumbnail(self, temp_db: Session):
        """Test thumbnail generation."""
        service = ImageService(temp_db)

        thumbnail = service.generate_thumbnail(
            episode_id="test_episode",
            prompt="Vibrant story cover",
        )

        assert thumbnail.exists()
        assert thumbnail.suffix == ".png"
        assert "cover" in thumbnail.name


class TestAudioService:
    """Test audio generation service."""

    def test_generate_narration(self, temp_db: Session):
        """Test narration generation."""
        service = AudioService(temp_db)

        audio_path = service.generate_narration(
            episode_id="test_episode",
            character_name="Finn",
            dialogue="Hello, I found something magical!",
            duration_seconds=5,
        )

        assert audio_path.exists()
        assert audio_path.suffix == ".wav"
        assert "finn" in audio_path.name.lower()

    def test_generate_scene_soundtrack(self, temp_db: Session):
        """Test background music generation."""
        service = AudioService(temp_db)

        music_path = service.generate_scene_soundtrack(
            episode_id="test_episode",
            scene_number=1,
            mood="adventure",
            duration_seconds=10,
        )

        assert music_path.exists()
        assert music_path.suffix == ".wav"

    def test_generate_sound_effects(self, temp_db: Session):
        """Test sound effect generation."""
        service = AudioService(temp_db)

        sfx_path = service.generate_sound_effects(
            episode_id="test_episode",
            effect_name="magic_sparkle",
            duration_seconds=2,
        )

        assert sfx_path.exists()
        assert sfx_path.suffix == ".wav"


class TestVideoService:
    """Test video generation service."""

    def test_generate_scene_video(self, temp_db: Session):
        """Test scene video generation."""
        service = VideoService(temp_db)

        video_path = service.generate_scene_video(
            episode_id="test_episode",
            scene_number=1,
            duration_seconds=5,
        )

        assert video_path.exists()
        assert video_path.suffix == ".mp4"
        assert "scene_001" in video_path.name

    def test_compose_video(self, temp_db: Session):
        """Test video composition."""
        service = VideoService(temp_db)

        # Generate test clips
        clip1 = service.generate_scene_video("test_episode", 1, 5)
        clip2 = service.generate_scene_video("test_episode", 2, 5)

        # Compose
        final = service.compose_video(
            episode_id="test_episode",
            clips=[clip1, clip2],
            resolution=(1920, 1080),
        )

        assert final.exists()
        assert final.name == "final.mp4"

    def test_generate_multiple_shorts(self, temp_db: Session):
        """Test Shorts generation."""
        service = VideoService(temp_db)

        main_video = service.generate_scene_video(
            episode_id="test_episode",
            scene_number=1,
            duration_seconds=300,
        )

        shorts = service.generate_multiple_shorts(
            episode_id="test_episode",
            video_path=main_video,
            count=2,
        )

        assert len(shorts) == 2
        for short in shorts:
            assert short.exists()
            assert short.suffix == ".mp4"


class TestSubtitleService:
    """Test subtitle generation."""

    def test_generate_srt(self, temp_db: Session):
        """Test SRT subtitle generation."""
        service = SubtitleService(temp_db)

        lines = [
            {"text": "Hello there!", "start_seconds": 0, "end_seconds": 2},
            {"text": "How are you?", "start_seconds": 2, "end_seconds": 4},
        ]

        srt_path = service.generate_srt("test_episode", lines)

        assert srt_path.exists()
        assert srt_path.suffix == ".srt"

        content = srt_path.read_text()
        assert "Hello there!" in content
        assert "00:00:00,000 --> 00:00:02,000" in content

    def test_generate_vtt(self, temp_db: Session):
        """Test VTT subtitle generation."""
        service = SubtitleService(temp_db)

        lines = [
            {"text": "Welcome!", "start_seconds": 0, "end_seconds": 2},
        ]

        vtt_path = service.generate_vtt("test_episode", lines)

        assert vtt_path.exists()
        assert vtt_path.suffix == ".vtt"

        content = vtt_path.read_text()
        assert "WEBVTT" in content
        assert "Welcome!" in content

    def test_generate_from_script(self, temp_db: Session):
        """Test subtitle generation from script."""
        service = SubtitleService(temp_db)

        script = """Finn: Look what I found!
Luna: That's amazing!
Milo: Can I help?"""

        result = service.generate_from_script("test_episode", script)

        assert "srt" in result
        assert "vtt" in result
        assert result["srt"].exists()
        assert result["vtt"].exists()


class TestMediaGenerationService:
    """Test full media generation pipeline."""

    def test_generate_episode_media(self, temp_db: Session):
        """Test end-to-end media generation."""
        # Create test episode first
        from apps.api.services import StoryGenerationService

        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test Story",
            synopsis="Test",
            item="Item",
            goal="goal",
        )
        episode.script = "Finn: Hello!\nLuna: Hi there!"
        temp_db.commit()

        # Generate media
        media_service = MediaGenerationService(temp_db)
        result = media_service.generate_episode_media(
            episode_id=episode.episode_id,
            generate_shorts=True,
        )

        assert result["status"] == "completed"
        assert result["main_video"] is not None
        assert len(result["shorts"]) == 2
        assert "srt" in result["subtitles"] or "vtt" in result["subtitles"]
        assert result["thumbnail"] is not None

    def test_get_generation_status(self, temp_db: Session):
        """Test generation status checking."""
        from apps.api.services import StoryGenerationService

        story_service = StoryGenerationService(temp_db)
        episode = story_service.create_episode_from_story(
            channel_id=1,
            title="Test",
            synopsis="Test",
            item="Item",
            goal="goal",
        )

        media_service = MediaGenerationService(temp_db)
        status = media_service.get_generation_status(episode.episode_id)

        assert status["episode_id"] == episode.episode_id
        assert "status" in status
        assert "progress" in status
