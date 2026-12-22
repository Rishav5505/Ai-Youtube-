"""Local production, audit trail and mock-only review."""
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import hashlib
from sqlalchemy import select
from apps.api.database import SessionLocal, init_db, settings
from apps.api.models import Episode, GenerationJob
from packages.story import plan
from packages.media import render
from providers.mock import authorize


def event(folder, action, **data):
    with (folder / "events.jsonl").open("a", encoding="utf8") as f:
        print(
            json.dumps(dict(at=datetime.now(timezone.utc).isoformat(), action=action, **data)),
            file=f,
        )


def produce(key, root=None):
    authorize()
    if not re.fullmatch("[a-z0-9-]{1,60}", key):
        raise ValueError("Invalid production ID")
    folder = Path(root or settings.storage_local_path) / key
    folder.mkdir(parents=True, exist_ok=True)
    with SessionLocal() as db:
        episode = plan(db, key)
        job = db.scalar(select(GenerationJob).filter_by(job_id=key))
        if job and job.status == "COMPLETED":
            return job.output
        if not job:
            job = GenerationJob(job_id=key, episode=episode, job_type="video", provider="mock")
            db.add(job)
        else:
            job.attempts += 1
        job.status = "RUNNING"
        db.commit()
        event(folder, "started", provider="mock", cost_usd=0)
        try:
            report = render(episode, folder)
            episode.video_file_path = str(folder / "preview.mp4")
            episode.thumbnail_file_path = str(folder / "cover-0.png")
            episode.video_file_size = report["preview.mp4"]["bytes"]
            episode.status = "REVIEW_PENDING"
            job.status = "COMPLETED"
            job.output = report
            job.error_message = None
            db.commit()
            event(folder, "review_requested", title=episode.title, seconds=300, shorts=2)
            return report
        except Exception as exc:
            db.rollback()
            job.status = episode.status = "FAILED"
            job.error_message = str(exc)
            db.commit()
            event(folder, "failed", error=str(exc))
            raise


def review(db, key, decision, *, made_for_kids, rights_checked, content_checked):
    episode = db.scalar(select(Episode).filter_by(episode_id=key))
    if not episode or episode.status != "REVIEW_PENDING":
        raise ValueError("No pending review")
    folder = Path(episode.video_file_path).parent
    if decision == "approve":
        if not all(
            x is True
            for x in (made_for_kids, episode.made_for_kids, rights_checked, content_checked)
        ):
            raise PermissionError("Complete the child audience, rights and content checks")
        job = db.scalar(select(GenerationJob).filter_by(job_id=key))
        for name in (
            ("pilot.mp4",)
            if job.provider == "local-piper"
            else ("preview.mp4", "short-1.mp4", "short-2.mp4")
        ):
            if (
                hashlib.sha256((folder / name).read_bytes()).hexdigest()
                != job.output[name]["sha256"]
            ):
                raise ValueError("Media changed since validation")
        episode.status = "APPROVED"
    elif decision == "revise":
        episode.status = "REVISION_REQUIRED"
    else:
        raise ValueError(decision)
    db.commit()
    event(folder, episode.status, publication=False)
    return episode.status


if __name__ == "__main__":
    init_db()
    print(json.dumps(produce("moon-lantern"), indent=2))
