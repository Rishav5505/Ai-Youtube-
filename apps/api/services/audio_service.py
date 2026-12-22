"""Audio generation and mixing service."""

from pathlib import Path
from sqlalchemy.orm import Session

from providers.mock import generate


class AudioService:
    """Generate and normalize audio for episodes."""

    def __init__(self, db: Session, storage_path: str = "output"):
        self.db = db
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def generate_narration(
        self,
        episode_id: str,
        character_name: str,
        dialogue: str,
        duration_seconds: float = 5,
    ) -> Path:
        """Generate TTS narration for dialogue."""
        audio_dir = self.storage_path / episode_id / "audio" / "narration"
        audio_dir.mkdir(parents=True, exist_ok=True)

        audio_path = generate(
            kind="speech",
            directory=str(audio_dir),
            seconds=max(1, int(duration_seconds)),
            provider="mock",
            cost=0,
            action="generate",
        )

        # Rename with character name
        char_audio = audio_dir / f"{character_name.lower()}_dialogue.wav"
        if char_audio.exists():
            char_audio.unlink()
        Path(audio_path).rename(char_audio)

        return char_audio

    def generate_scene_soundtrack(
        self,
        episode_id: str,
        scene_number: int,
        mood: str = "adventure",
        duration_seconds: float = 10,
    ) -> Path:
        """Generate background music/soundtrack for scene."""
        music_dir = self.storage_path / episode_id / "audio" / "music"
        music_dir.mkdir(parents=True, exist_ok=True)

        audio_path = generate(
            kind="speech",  # Using speech as placeholder for audio
            directory=str(music_dir),
            seconds=max(1, int(duration_seconds)),
            provider="mock",
            cost=0,
            action="generate",
        )

        music_file = music_dir / f"scene_{scene_number:03d}_{mood}.wav"
        if music_file.exists():
            music_file.unlink()
        Path(audio_path).rename(music_file)

        return music_file

    def generate_sound_effects(
        self,
        episode_id: str,
        effect_name: str,
        duration_seconds: float = 2,
    ) -> Path:
        """Generate sound effect."""
        sfx_dir = self.storage_path / episode_id / "audio" / "sfx"
        sfx_dir.mkdir(parents=True, exist_ok=True)

        audio_path = generate(
            kind="speech",
            directory=str(sfx_dir),
            seconds=max(1, int(duration_seconds)),
            provider="mock",
            cost=0,
            action="generate",
        )

        sfx_file = sfx_dir / f"{effect_name}.wav"
        if sfx_file.exists():
            sfx_file.unlink()
        Path(audio_path).rename(sfx_file)

        return sfx_file

    def normalize_audio(
        self,
        input_path: Path,
        output_path: Path,
        target_loudness: float = -16.0,
    ) -> Path:
        """Normalize audio to target loudness (LUFS)."""
        # Mock implementation - in production would use ffmpeg-python
        import shutil
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(input_path, output_path)
        return output_path

    def mix_audio_tracks(
        self,
        episode_id: str,
        tracks: dict[str, Path],
        output_name: str = "final_mix.wav",
    ) -> Path:
        """Mix multiple audio tracks."""
        audio_dir = self.storage_path / episode_id / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)

        # Mock implementation - simply copy first track
        # In production would use ffmpeg-python or pydub
        output_path = audio_dir / output_name
        if tracks:
            first_track = next(iter(tracks.values()))
            import shutil
            shutil.copy(first_track, output_path)

        return output_path
