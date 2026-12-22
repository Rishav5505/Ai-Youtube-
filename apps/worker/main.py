"""
Celery worker service for ToonNova AI Studio.
Processes background tasks for generation, processing, and publishing.
"""

import logging

from apps.api.config import get_settings

from celery import Celery
from celery.schedules import crontab

settings = get_settings()
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Celery app
app = Celery(
    "toonnova_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

# Celery configuration
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    result_expires=3600,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes hard limit
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Beat schedule for daily tasks
app.conf.beat_schedule = (
    {
        "daily-production": {
            "task": "tasks.daily_production",
            "schedule": crontab(
                hour=int(settings.daily_production_start_time[:2]),
                minute=int(settings.daily_production_start_time[3:]),
            ),  # 6:00 AM IST
        },
    }
    if settings.scheduler_enabled and settings.recurring_production_enabled
    else {}
)


@app.task(name="tasks.probe")
def probe():
    return "pong"


@app.task(name="tasks.daily_production")
def daily_production():
    if not (settings.scheduler_enabled and settings.recurring_production_enabled):
        return {"status": "disabled"}
    from datetime import timedelta

    tomorrow = app.now().date() + timedelta(days=1)
    return render_video("daily-" + tomorrow.isoformat())


@app.task(name="tasks.generate_story")
def generate_story(key):
    from apps.api.database import SessionLocal, init_db
    from packages.story import plan

    init_db()
    with SessionLocal() as db:
        episode = plan(db, key)
        db.commit()
        return episode.title


@app.task(name="tasks.render_video")
def render_video(key):
    from redis import Redis
    from apps.api.database import init_db
    from packages.studio import produce

    with Redis.from_url(settings.redis_url) as client:
        lock = client.lock("toonnova:render", timeout=1900)
        if not lock.acquire(blocking=False):
            return {"status": "busy"}
        try:
            init_db()
            return produce(key)
        finally:
            lock.release()


# A harmless scheduled task verifies Beat, Redis, and worker delivery together.
@app.task(name="tasks.heartbeat")
def heartbeat():
    from redis import Redis

    with Redis.from_url(settings.redis_url) as client:
        client.set("toonnova:beat:alive", "1", ex=45)


app.conf.beat_schedule["service-heartbeat"] = {
    "task": "tasks.heartbeat",
    "schedule": 15.0,
}
