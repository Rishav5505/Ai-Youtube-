"""Quality validation service."""

import json
import subprocess
from pathlib import Path
from sqlalchemy.orm import Session

from apps.api.models import Episode


class QualityService:
    """Validate quality of generated media."""

    def __init__(self, db: Session):
        self.db = db

    def validate_video(self, video_path: Path) -> dict:
        """Validate video file using FFprobe."""
        if not video_path.exists():
            return {
                "valid": False,
                "errors": ["Video file not found"],
                "file_path": str(video_path),
            }

        try:
            # Use ffprobe to get video info
            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,duration",
                    "-of", "json",
                    str(video_path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode != 0:
                return {
                    "valid": False,
                    "errors": ["FFprobe failed to read video"],
                    "file_path": str(video_path),
                }

            info = json.loads(result.stdout)
            streams = info.get("streams", [])

            if not streams:
                return {
                    "valid": False,
                    "errors": ["No video streams found"],
                    "file_path": str(video_path),
                }

            stream = streams[0]
            errors = []
            warnings = []

            # Validate codec
            codec = stream.get("codec_name", "").lower()
            if codec not in ["h264", "h265", "hevc", "vp8", "vp9", "av1"]:
                warnings.append(f"Unusual codec: {codec}")

            # Validate resolution
            width = stream.get("width", 0)
            height = stream.get("height", 0)
            if width < 640 or height < 360:
                errors.append(f"Resolution too low: {width}x{height}")
            if width > 7680 or height > 4320:
                warnings.append(f"Resolution very high: {width}x{height}")

            # Validate duration
            duration_str = stream.get("duration", "0")
            try:
                duration = float(duration_str)
                if duration < 1:
                    errors.append("Video duration too short (<1 second)")
                if duration > 86400:  # 24 hours
                    warnings.append("Video duration very long (>24 hours)")
            except ValueError:
                warnings.append("Could not parse duration")

            # File size check
            file_size = video_path.stat().st_size
            if file_size < 100000:  # 100 KB
                errors.append("Video file too small (<100 KB)")

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "codec": codec,
                "resolution": f"{width}x{height}",
                "duration_seconds": float(duration_str) if duration_str else 0,
                "file_size_mb": file_size / (1024 * 1024),
            }

        except subprocess.TimeoutExpired:
            return {
                "valid": False,
                "errors": ["FFprobe timeout"],
                "file_path": str(video_path),
            }
        except Exception as e:
            return {
                "valid": False,
                "errors": [str(e)],
                "file_path": str(video_path),
            }

    def validate_audio(self, audio_path: Path) -> dict:
        """Validate audio file using FFprobe."""
        if not audio_path.exists():
            return {
                "valid": False,
                "errors": ["Audio file not found"],
                "file_path": str(audio_path),
            }

        try:
            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "error",
                    "-select_streams", "a:0",
                    "-show_entries", "stream=codec_type,codec_name,sample_rate,channels,duration",
                    "-of", "json",
                    str(audio_path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode != 0:
                return {
                    "valid": False,
                    "errors": ["FFprobe failed to read audio"],
                    "file_path": str(audio_path),
                }

            info = json.loads(result.stdout)
            streams = info.get("streams", [])

            if not streams:
                return {
                    "valid": False,
                    "errors": ["No audio streams found"],
                    "file_path": str(audio_path),
                }

            stream = streams[0]
            errors = []

            # Validate sample rate
            sample_rate = int(stream.get("sample_rate", 0))
            if sample_rate < 16000:
                errors.append(f"Sample rate too low: {sample_rate} Hz")
            if sample_rate > 192000:
                errors.append(f"Sample rate too high: {sample_rate} Hz")

            # Validate channels
            channels = int(stream.get("channels", 0))
            if channels < 1 or channels > 6:
                errors.append(f"Unusual channel count: {channels}")

            # File size check
            file_size = audio_path.stat().st_size
            if file_size < 1000:  # 1 KB
                errors.append("Audio file too small (<1 KB)")

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "sample_rate": sample_rate,
                "channels": channels,
                "duration_seconds": float(stream.get("duration", 0)),
                "file_size_kb": file_size / 1024,
            }

        except subprocess.TimeoutExpired:
            return {
                "valid": False,
                "errors": ["FFprobe timeout"],
                "file_path": str(audio_path),
            }
        except Exception as e:
            return {
                "valid": False,
                "errors": [str(e)],
                "file_path": str(audio_path),
            }

    def generate_quality_report(self, episode_id: str) -> dict:
        """Generate quality report for entire episode."""
        from apps.api.models import Episode
        from sqlalchemy import select

        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )

        if not episode:
            return {
                "episode_id": episode_id,
                "valid": False,
                "errors": ["Episode not found"],
            }

        report = {
            "episode_id": episode_id,
            "title": episode.title,
            "video": None,
            "audio": None,
            "subtitles": None,
            "thumbnail": None,
            "overall_valid": True,
        }

        # Validate video
        if episode.video_file_path:
            video_result = self.validate_video(Path(episode.video_file_path))
            report["video"] = video_result
            if not video_result.get("valid"):
                report["overall_valid"] = False

        # Validate thumbnail
        if episode.thumbnail_file_path:
            thumb_path = Path(episode.thumbnail_file_path)
            if thumb_path.exists():
                report["thumbnail"] = {
                    "valid": True,
                    "file_path": str(thumb_path),
                    "file_size_kb": thumb_path.stat().st_size / 1024,
                }
            else:
                report["thumbnail"] = {
                    "valid": False,
                    "errors": ["Thumbnail not found"],
                }
                report["overall_valid"] = False

        return report
