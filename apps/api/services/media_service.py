"""Media generation orchestration service."""

from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import select

from apps.api.models import Episode, GenerationJob
from apps.api.services.image_service import ImageService
from apps.api.services.audio_service import AudioService
from apps.api.services.video_service import VideoService
from apps.api.services.subtitle_service import SubtitleService


class MediaGenerationService:
    """Orchestrate end-to-end media generation pipeline."""

    def __init__(self, db: Session, storage_path: str = "output"):
        self.db = db
        self.storage_path = Path(storage_path)

        self.image_service = ImageService(db, storage_path)
        self.audio_service = AudioService(db, storage_path)
        self.video_service = VideoService(db, storage_path)
        self.subtitle_service = SubtitleService(db, storage_path)

    def generate_episode_media(
        self,
        episode_id: str,
        generate_shorts: bool = True,
    ) -> dict:
        """Generate all media for episode (main + shorts + subtitles)."""
        from apps.api.models import Episode

        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        # Create generation job record
        import uuid
        job = GenerationJob(
            job_id=str(uuid.uuid4()),
            episode_id=episode.id,
            job_type="full_pipeline",
            status="in_progress",
            provider="mock",
        )
        self.db.add(job)
        self.db.commit()

        try:
            result = {
                "episode_id": episode_id,
                "main_video": None,
                "shorts": [],
                "subtitles": {},
                "thumbnail": None,
                "status": "in_progress",
            }

            # Generate main video
            main_video = self._generate_main_video(episode_id, episode)
            result["main_video"] = str(main_video)

            # Generate vertical Shorts
            if generate_shorts:
                shorts = self._generate_shorts(episode_id, main_video)
                result["shorts"] = [str(s) for s in shorts]

            # Generate subtitles
            if episode.script:
                subtitles = self._generate_subtitles(episode_id, episode.script)
                result["subtitles"] = {k: str(v) for k, v in subtitles.items()}

            # Generate thumbnail
            thumbnail = self._generate_thumbnail(episode_id)
            result["thumbnail"] = str(thumbnail)

            # Update episode status
            episode.status = "MEDIA_READY"
            episode.video_file_path = str(main_video)

            # Update job
            job.status = "completed"
            job.metadata_json = {
                "main_video": str(main_video),
                "shorts_count": len(result["shorts"]),
            }

            self.db.commit()
            result["status"] = "completed"

            return result

        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            self.db.commit()
            raise

    def _generate_main_video(self, episode_id: str, episode) -> Path:
        """Generate main full-length video."""
        # For now, generate a single video clip
        # In production: generate each scene, compose, add audio
        video_path = self.video_service.generate_scene_video(
            episode_id=episode_id,
            scene_number=1,
            duration_seconds=300,  # 5 minutes
            resolution=(1920, 1080),
        )
        return video_path

    def _generate_shorts(self, episode_id: str, main_video: Path) -> list[Path]:
        """Generate vertical Shorts from main video."""
        shorts = self.video_service.generate_multiple_shorts(
            episode_id=episode_id,
            video_path=main_video,
            count=2,
        )
        return shorts

    def _generate_subtitles(self, episode_id: str, script: str) -> dict[str, Path]:
        """Generate subtitles from script."""
        return self.subtitle_service.generate_from_script(
            episode_id=episode_id,
            script=script,
            total_duration_seconds=300,
        )

    def _generate_thumbnail(self, episode_id: str) -> Path:
        """Generate thumbnail."""
        return self.image_service.generate_thumbnail(
            episode_id=episode_id,
            prompt="Vibrant animated story cover",
            size=(1280, 720),
        )

    def get_generation_status(self, episode_id: str) -> dict:
        """Get status of media generation job."""
        from apps.api.models import Episode

        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        job = self.db.scalar(
            select(GenerationJob).filter_by(episode_id=episode.id)
        )

        if not job:
            return {
                "episode_id": episode_id,
                "status": "not_started",
                "progress": 0,
            }

        return {
            "episode_id": episode_id,
            "job_id": job.id,
            "status": job.status,
            "progress": self._calculate_progress(job),
            "created_at": job.created_at,
            "updated_at": job.updated_at,
        }

    def _calculate_progress(self, job: GenerationJob) -> int:
        """Calculate job progress percentage."""
        status_progress = {
            "queued": 0,
            "in_progress": 50,
            "completed": 100,
            "failed": -1,
        }
        return status_progress.get(job.status, 0)
