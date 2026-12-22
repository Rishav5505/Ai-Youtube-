"""Validate and register the local pilot, leaving its review pending."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from apps.api.database import init_db, SessionLocal
from apps.api.models import Channel, User, Episode, GenerationJob
from packages.pilot_audio import OUT, LINES


def register():
    init_db()
    path = OUT / "pilot.mp4"
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
    )["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    if (
        int(video["nb_frames"]) != 1050
        or float(video["duration"]) != 42
        or {s["codec_type"] for s in streams} != {"audio", "video", "subtitle"}
    ):
        raise ValueError("Incomplete pilot")
    key = "lantern-flight"
    report = {
        path.name: dict(
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            bytes=path.stat().st_size,
            seconds=42,
        )
    }
    with SessionLocal() as db:
        episode = db.query(Episode).filter_by(episode_id=key).first()
        if not episode:
            channel = db.query(Channel).filter_by(
                youtube_channel_id="local-production"
            ).first() or Channel(
                user=User(name="Local production", email="pilot@example.invalid"),
                youtube_channel_id="local-production",
                channel_name="ToonNova",
            )
            episode = Episode(
                episode_id=key,
                channel=channel,
                title="Moon Lantern",
                target_runtime_seconds=42,
                script="\n".join(LINES),
                made_for_kids=True,
                video_file_path=str(path),
            )
            job = GenerationJob(
                job_id=key,
                episode=episode,
                provider="local-piper",
                job_type="video",
                status="COMPLETED",
            )
            db.add(job)
        else:
            job = db.query(GenerationJob).filter_by(job_id=key).one()
        if job.output != report:
            episode.status = "REVIEW_PENDING"
            job.output = report
        db.commit()
    public = Path("apps/dashboard/public") / key
    public.mkdir(parents=True, exist_ok=True)
    for name in ["pilot.mp4", "Finn.png", "Luna.png", "Milo.png"]:
        shutil.copy2(OUT / name, public / name)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            "3",
            "-i",
            str(path),
            "-frames:v",
            "1",
            str(public / "poster.png"),
        ],
        check=True,
    )
    (OUT / "quality.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    register()
