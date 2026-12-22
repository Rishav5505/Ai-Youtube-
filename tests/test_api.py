import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import configure_mappers
from apps.api import database
from apps.api.main import app
from apps.api.config import Settings
from apps.worker.main import daily_production


def test_health_and_schema(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'db.sqlite'}")
    monkeypatch.setattr(database, "engine", engine)
    with TestClient(app) as client:
        for url in ["/health", "/api/health"]:
            assert client.get(url).json()["status"] == "ok"
        assert client.post("/publish").status_code == 404
    configure_mappers()
    assert len(inspect(engine).get_table_names()) >= 13
    engine.dispose()


@pytest.mark.parametrize(
    "key,value",
    [
        ("llm_provider", "openai"),
        ("image_provider", "gemini"),
        ("video_provider", "runway"),
        ("tts_provider", "google"),
        ("max_daily_cost_usd", 1),
        ("max_monthly_cost_usd", 1),
        ("max_episode_cost_usd", 1),
        ("private_upload_enabled", True),
        ("publishing_enabled", True),
        ("require_human_approval", False),
        ("dry_run", False),
        ("max_daily_cost_usd", float("nan")),
    ],
)
def test_block_unsafe_config(key, value, monkeypatch):
    monkeypatch.setenv(key.upper(), str(value))
    with pytest.raises(ValidationError):
        Settings()


def test_daily_disabled(monkeypatch):
    from apps.worker import main

    monkeypatch.setattr(main, "settings", Settings(scheduler_enabled=False))
    assert daily_production()["status"] == "disabled"
