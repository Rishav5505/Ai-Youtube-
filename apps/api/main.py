"""
Main FastAPI application for ToonNova AI Studio API.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from apps.api.config import get_settings
from apps.api.database import init_db
from apps.api.routers import stories, characters, media, safety, automation, production

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    # Startup
    logger.info("🚀 ToonNova API Starting...")
    try:
        init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

    yield

    # Shutdown
    logger.info("🛑 ToonNova API Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Automated AI-powered animation production system for YouTube",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000", "http://localhost:8000"]
    if settings.is_development
    else ["https://toonnova.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(stories.router)
app.include_router(characters.router)
app.include_router(media.router)
app.include_router(safety.router)
app.include_router(automation.router)
app.include_router(production.router)

# Health check endpoint
@app.get("/api/health")
@app.get("/health", tags=["System"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.app_env,
        "version": "0.1.0",
    }


@app.get("/api/services")
def services():
    from redis import Redis
    from apps.api.database import engine
    from apps.worker.main import app as celery

    result = dict(api=True, database=False, redis=False, worker=False)
    try:
        with engine.connect() as connection:
            result["database"] = connection.exec_driver_sql("SELECT 1").scalar() == 1
    except Exception:
        logger.exception("Database probe failed")
    try:
        with Redis.from_url(
            settings.redis_url, socket_connect_timeout=1, socket_timeout=1
        ) as redis:
            result["redis"] = redis.ping()
        result["worker"] = bool(celery.control.inspect(timeout=1).ping())
    except Exception:
        logger.exception("Queue probe failed")
    return result


@app.get("/api/operations")
def operations():
    from apps.api.database import SessionLocal
    from packages.operations import summary

    with SessionLocal() as db:
        return summary(db)


@app.get("/api/episodes")
def episodes():
    from apps.api.database import SessionLocal
    from apps.api.models import Episode

    with SessionLocal() as db:
        return [
            dict(
                id=e.episode_id,
                title=e.title,
                status=e.status,
                cost=e.actual_cost_usd,
                seconds=e.target_runtime_seconds,
            )
            for e in db.query(Episode).order_by(Episode.id.desc()).limit(50)
        ]


@app.get("/api/episodes/{key}/{asset}")
def preview(key: str, asset: str):
    from pathlib import Path
    from fastapi.responses import FileResponse
    from apps.api.database import SessionLocal
    from apps.api.models import Episode

    if asset not in {
        "preview.mp4",
        "short-1.mp4",
        "short-2.mp4",
        "quality.json",
        "story.json",
        "captions.vtt",
        "captions.srt",
        "cover-0.png",
    }:
        raise HTTPException(404)
    with SessionLocal() as db:
        episode = db.query(Episode).filter_by(episode_id=key).first()
        if not episode or not episode.video_file_path:
            raise HTTPException(404)
        path = Path(episode.video_file_path).parent / asset
        if not path.is_file() or not path.resolve().is_relative_to(
            Path(settings.storage_local_path).resolve()
        ):
            raise HTTPException(404)
        return FileResponse(path)


# Root endpoint
@app.get("/", tags=["System"])
async def root():
    """Root endpoint."""
    return {
        "message": "ToonNova AI Studio API",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
    }


# Error handlers
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle ValueError exceptions."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "apps.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level="info",
    )
