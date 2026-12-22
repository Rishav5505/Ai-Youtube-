"""Subtitle generation service."""

from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import select

from apps.api.models import Episode, Scene


class SubtitleService:
    """Generate SRT and VTT subtitles."""

    def __init__(self, db: Session, storage_path: str = "output"):
        self.db = db
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def generate_srt(
        self,
        episode_id: str,
        subtitle_lines: list[dict],
    ) -> Path:
        """Generate SRT subtitle file."""
        sub_dir = self.storage_path / episode_id / "subtitles"
        sub_dir.mkdir(parents=True, exist_ok=True)

        srt_path = sub_dir / "captions.srt"

        with open(srt_path, "w", encoding="utf-8") as f:
            for idx, line in enumerate(subtitle_lines, 1):
                start = self._format_timestamp(line["start_seconds"])
                end = self._format_timestamp(line["end_seconds"])
                text = line["text"]

                f.write(f"{idx}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n")
                f.write("\n")

        return srt_path

    def generate_vtt(
        self,
        episode_id: str,
        subtitle_lines: list[dict],
    ) -> Path:
        """Generate VTT subtitle file."""
        sub_dir = self.storage_path / episode_id / "subtitles"
        sub_dir.mkdir(parents=True, exist_ok=True)

        vtt_path = sub_dir / "captions.vtt"

        with open(vtt_path, "w", encoding="utf-8") as f:
            f.write("WEBVTT\n\n")

            for line in subtitle_lines:
                start = self._format_timestamp(line["start_seconds"])
                end = self._format_timestamp(line["end_seconds"])
                text = line["text"]

                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n")
                f.write("\n")

        return vtt_path

    def generate_from_script(
        self,
        episode_id: str,
        script: str,
        total_duration_seconds: int = 300,
    ) -> dict[str, Path]:
        """Generate subtitles from dialogue script."""
        lines = script.split("\n")
        subtitle_lines = []
        current_time = 0
        words_per_second = 2.5  # Average speech rate

        for line in lines:
            if not line.strip():
                continue

            # Parse "Character: Dialogue" format
            if ":" in line:
                parts = line.split(":", 1)
                dialogue = parts[1].strip()

                # Estimate duration based on word count
                word_count = len(dialogue.split())
                duration = word_count / words_per_second

                subtitle_lines.append({
                    "text": dialogue,
                    "start_seconds": current_time,
                    "end_seconds": current_time + duration,
                })

                current_time += duration

        # Generate both formats
        srt = self.generate_srt(episode_id, subtitle_lines)
        vtt = self.generate_vtt(episode_id, subtitle_lines)

        return {"srt": srt, "vtt": vtt}

    def _format_timestamp(self, seconds: float) -> str:
        """Format timestamp for subtitle files."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def get_episode_subtitles(self, episode_id: str) -> dict[str, Path]:
        """Get subtitle files for episode."""
        sub_dir = self.storage_path / episode_id / "subtitles"

        return {
            "srt": sub_dir / "captions.srt",
            "vtt": sub_dir / "captions.vtt",
        }
