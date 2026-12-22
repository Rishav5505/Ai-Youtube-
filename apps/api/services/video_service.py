"""Video generation and composition service."""

from pathlib import Path
from sqlalchemy.orm import Session

from providers.mock import generate


class VideoService:
    """Generate and compose video clips."""

    def __init__(self, db: Session, storage_path: str = "output"):
        self.db = db
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def generate_scene_video(
        self,
        episode_id: str,
        scene_number: int,
        duration_seconds: int = 5,
        resolution: tuple[int, int] = (1920, 1080),
    ) -> Path:
        """Generate video clip for scene."""
        video_dir = self.storage_path / episode_id / "video" / "clips"
        video_dir.mkdir(parents=True, exist_ok=True)

        video_path = generate(
            kind="video",
            directory=str(video_dir),
            seconds=duration_seconds,
            provider="mock",
            cost=0,
            action="generate",
        )

        # Rename with scene number
        scene_video = video_dir / f"scene_{scene_number:03d}.mp4"
        if scene_video.exists():
            scene_video.unlink()
        Path(video_path).rename(scene_video)

        return scene_video

    def generate_video_clip_from_image(
        self,
        image_path: Path,
        duration_seconds: int = 5,
        fps: int = 24,
    ) -> Path:
        """Generate video clip from still image."""
        output_dir = image_path.parent.parent / "video"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Mock: use existing video generation
        video_path = generate(
            kind="video",
            directory=str(output_dir),
            seconds=duration_seconds,
            request={"provider": "mock", "cost": 0, "action": "generate"},
        )

        output_file = output_dir / f"from_{image_path.stem}.mp4"
        Path(video_path).rename(output_file)

        return output_file

    def compose_video(
        self,
        episode_id: str,
        clips: list[Path],
        audio_path: Path | None = None,
        resolution: tuple[int, int] = (1920, 1080),
        fps: int = 24,
    ) -> Path:
        """Compose multiple video clips into one."""
        output_dir = self.storage_path / episode_id / "video"
        output_dir.mkdir(parents=True, exist_ok=True)

        final_video = output_dir / "final.mp4"

        # Mock implementation - generate single video
        # In production would use ffmpeg-python to concatenate clips
        if not final_video.exists():
            video_path = generate(
                kind="video",
                directory=str(output_dir),
                seconds=len(clips) * 5,  # Assume 5 sec per clip
                provider="mock",
                cost=0,
                action="generate",
            )
            Path(video_path).rename(final_video)

        return final_video

    def add_subtitles_to_video(
        self,
        video_path: Path,
        subtitle_path: Path,
        output_path: Path | None = None,
    ) -> Path:
        """Burn subtitles into video."""
        if output_path is None:
            output_path = video_path.parent / f"{video_path.stem}_subtitled.mp4"

        # Mock implementation - copy video
        # In production would use ffmpeg to burn subtitles
        import shutil
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(video_path, output_path)

        return output_path

    def resize_for_shorts(
        self,
        video_path: Path,
        output_dir: Path | None = None,
        resolution: tuple[int, int] = (540, 960),
    ) -> Path:
        """Resize video to vertical format (Shorts)."""
        if output_dir is None:
            output_dir = video_path.parent / "shorts"
        output_dir.mkdir(parents=True, exist_ok=True)

        short_path = output_dir / f"{video_path.stem}_short.mp4"

        # Mock implementation - generate new video
        video_data = generate(
            kind="video",
            directory=str(output_dir),
            seconds=60,
            provider="mock",
            cost=0,
            action="generate",
        )
        Path(video_data).rename(short_path)

        return short_path

    def generate_multiple_shorts(
        self,
        episode_id: str,
        video_path: Path,
        count: int = 2,
    ) -> list[Path]:
        """Generate multiple vertical Shorts from main video."""
        shorts_dir = self.storage_path / episode_id / "video" / "shorts"
        shorts_dir.mkdir(parents=True, exist_ok=True)

        shorts = []
        for i in range(count):
            short_video = generate(
                kind="video",
                directory=str(shorts_dir),
                seconds=60,
                provider="mock",
                cost=0,
                action="generate",
            )
            short_path = shorts_dir / f"short_{i+1}.mp4"
            if short_path.exists():
                short_path.unlink()
            Path(short_video).rename(short_path)
            shorts.append(short_path)

        return shorts
