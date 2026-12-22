"""YouTube integration service."""

import uuid
from pathlib import Path
from sqlalchemy.orm import Session

from apps.api.models import Episode
from apps.api.config import get_settings


class YouTubeService:
    """Handle YouTube operations (upload, scheduling, etc.)."""

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()

    def upload_private_video(
        self,
        episode_id: str,
        video_path: Path,
        title: str,
        description: str,
        tags: list[str] | None = None,
        thumbnail_path: Path | None = None,
    ) -> dict:
        """Upload video to YouTube as private (unlisted)."""
        if not self.settings.publishing_enabled and not self.settings.dry_run:
            raise PermissionError("Publishing is disabled")

        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        # Mock implementation - in production would use YouTube API
        # For now, generate a mock video ID and return success
        mock_video_id = f"mock_{uuid.uuid4().hex[:11]}"

        return {
            "success": True,
            "video_id": mock_video_id,
            "title": title,
            "privacy_status": "unlisted",
            "url": f"https://youtube.com/watch?v={mock_video_id}",
            "size_mb": video_path.stat().st_size / (1024 * 1024),
            "mode": "dry_run" if self.settings.dry_run else "mock",
        }

    def schedule_publish(
        self,
        video_id: str,
        publish_time,
        title: str = "",
        description: str = "",
    ) -> dict:
        """Schedule video for publishing at specific time."""
        from datetime import datetime

        if not isinstance(publish_time, datetime):
            raise ValueError("publish_time must be datetime")

        # Validate time is in future
        if publish_time <= datetime.utcnow():
            raise ValueError("publish_time must be in the future")

        # Mock implementation
        return {
            "success": True,
            "video_id": video_id,
            "scheduled_publish_time": publish_time.isoformat(),
            "privacy_status": "private",
            "mode": "dry_run" if self.settings.dry_run else "mock",
        }

    def set_thumbnail(
        self,
        video_id: str,
        thumbnail_path: Path,
    ) -> dict:
        """Set custom thumbnail for video."""
        if not thumbnail_path.exists():
            raise FileNotFoundError(f"Thumbnail not found: {thumbnail_path}")

        # Mock implementation
        return {
            "success": True,
            "video_id": video_id,
            "thumbnail_path": str(thumbnail_path),
            "size_kb": thumbnail_path.stat().st_size / 1024,
        }

    def add_to_playlist(
        self,
        video_id: str,
        playlist_id: str = "ToonNova_Episodes",
    ) -> dict:
        """Add video to playlist."""
        # Mock implementation
        return {
            "success": True,
            "video_id": video_id,
            "playlist_id": playlist_id,
        }

    def add_captions(
        self,
        video_id: str,
        caption_file: Path,
        language: str = "en",
    ) -> dict:
        """Add captions to video."""
        if not caption_file.exists():
            raise FileNotFoundError(f"Caption file not found: {caption_file}")

        # Mock implementation
        return {
            "success": True,
            "video_id": video_id,
            "language": language,
            "caption_file": str(caption_file),
        }

    def get_authenticated(self) -> bool:
        """Check if YouTube credentials are configured."""
        # In production, would check for valid OAuth token
        # For now, check environment - look for channel ID or dry run mode
        try:
            return bool(getattr(self.settings, "youtube_channel_id", None)) or self.settings.dry_run
        except AttributeError:
            return False

    def authenticate(self) -> dict:
        """Start OAuth flow for YouTube authentication."""
        # Mock implementation - in production would handle OAuth
        return {
            "status": "mock",
            "message": "YouTube authentication not implemented in mock mode",
            "next_step": "Configure YOUTUBE_CLIENT_ID in environment",
        }

    def validate_credentials(self) -> dict:
        """Validate YouTube credentials."""
        if not self.get_authenticated():
            return {
                "valid": False,
                "reason": "No YouTube credentials configured",
                "setup_needed": True,
            }

        return {
            "valid": True,
            "authenticated": True,
            "mode": "dry_run" if self.settings.dry_run else "production",
        }

    def prepare_upload(
        self,
        episode: Episode,
    ) -> dict:
        """Prepare episode for YouTube upload."""
        errors = []

        if not episode.video_file_path:
            errors.append("Video file path not set")

        if not Path(episode.video_file_path or "").exists():
            errors.append("Video file not found")

        if not episode.thumbnail_file_path:
            errors.append("Thumbnail not set")

        if not episode.title:
            errors.append("Episode title not set")

        if errors:
            return {
                "ready": False,
                "errors": errors,
            }

        return {
            "ready": True,
            "video_path": episode.video_file_path,
            "title": episode.title,
            "description": episode.synopsis or "",
            "thumbnail_path": episode.thumbnail_file_path,
            "metadata": episode.metadata_json or {},
        }
