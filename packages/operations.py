"""Offline notifications and analytics. Does not deliver or contact external services."""
from sqlalchemy import select
from apps.api.models import Episode, GenerationJob


def summary(db):
    episodes = list(db.scalars(select(Episode)))
    jobs = list(db.scalars(select(GenerationJob)))
    pending = [e for e in episodes if e.status == "REVIEW_PENDING"]
    return {
        "mode": "mock",
        "notifications": [
            {"channel": channel, "message": f"Review requested for {e.title}", "sent": False}
            for e in pending
            for channel in ("email", "telegram")
        ],
        "analytics": {
            "renders": sum(job.status == "COMPLETED" for job in jobs),
            "failed": sum(job.status == "FAILED" for job in jobs),
            "seconds_ready": sum(e.target_runtime_seconds or 0 for e in pending),
            "cost_usd": sum(job.actual_cost_usd or 0 for job in jobs),
            "platform_metrics": None,
        },
    }
