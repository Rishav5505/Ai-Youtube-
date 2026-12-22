"""Image generation service."""

from pathlib import Path
from sqlalchemy.orm import Session

from providers.mock import generate


class ImageService:
    """Generate images from scene descriptions."""

    def __init__(self, db: Session, storage_path: str = "output"):
        self.db = db
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def generate_scene_image(
        self,
        episode_id: str,
        scene_number: int,
        prompt: str,
        size: tuple[int, int] = (1920, 1080),
    ) -> Path:
        """Generate image for scene."""
        episode_dir = self.storage_path / episode_id / "scenes"
        episode_dir.mkdir(parents=True, exist_ok=True)

        image_path = generate(
            kind="image",
            directory=str(episode_dir),
            provider="mock",
            cost=0,
            action="generate",
        )

        # Rename with scene number
        scene_image = episode_dir / f"scene_{scene_number:03d}.png"
        if scene_image.exists():
            scene_image.unlink()
        Path(image_path).rename(scene_image)

        return scene_image

    def generate_character_reference(
        self,
        character_id: str,
        character_name: str,
        prompt: str,
        size: tuple[int, int] = (512, 512),
    ) -> Path:
        """Generate character reference sheet."""
        char_dir = self.storage_path / "characters" / character_id
        char_dir.mkdir(parents=True, exist_ok=True)

        image_path = generate(
            kind="image",
            directory=str(char_dir),
            provider="mock",
            cost=0,
            action="generate",
        )

        char_image = char_dir / f"{character_name.lower()}_reference.png"
        if char_image.exists():
            char_image.unlink()
        Path(image_path).rename(char_image)

        return char_image

    def generate_thumbnail(
        self,
        episode_id: str,
        prompt: str = "Vibrant animated story cover",
        size: tuple[int, int] = (1280, 720),
    ) -> Path:
        """Generate thumbnail for episode."""
        thumb_dir = self.storage_path / episode_id / "thumbnails"
        thumb_dir.mkdir(parents=True, exist_ok=True)

        image_path = generate(
            kind="image",
            directory=str(thumb_dir),
            provider="mock",
            cost=0,
            action="generate",
        )

        thumbnail = thumb_dir / "cover.png"
        if thumbnail.exists():
            thumbnail.unlink()
        Path(image_path).rename(thumbnail)

        return thumbnail
