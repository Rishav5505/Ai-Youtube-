"""Local checklist rehearsal. No upload client, token or outbound transport."""
from datetime import datetime, timezone
from sqlalchemy import select
from apps.api.models import Episode, YouTubeUpload


def simulate(db, key, when, fail=False):
    if when.tzinfo is None or when <= datetime.now(timezone.utc):
        raise ValueError("Choose a future zoned time")
    episode = db.scalar(select(Episode).filter_by(episode_id=key))
    if not episode or episode.status != "APPROVED" or not episode.made_for_kids:
        raise PermissionError("An approved child audience review is required")
    identity = "simulation-" + key
    row = db.scalar(select(YouTubeUpload).filter_by(upload_id=identity))
    if row and row.status != "MOCK_FAILED":
        raise ValueError("Duplicate simulation")
    if row is None:
        row = YouTubeUpload(
            upload_id=identity,
            episode=episode,
            channel=episode.channel,
            made_for_kids=True,
            privacy_status="private",
            ai_disclosure_enabled=True,
        )
        db.add(row)
    row.status = "MOCK_FAILED" if fail else "MOCK_VALIDATED"
    row.metadata_json = {"simulated_time": when.isoformat(), "network_requests": 0}
    db.commit()
    return row.status
