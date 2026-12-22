import hashlib
from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from apps.api.database import Base
from apps.api.models import Episode, Character
from packages import studio
from packages.rehearsal import simulate

FUTURE = datetime.now(timezone.utc) + timedelta(days=1)
CHECKS = dict(made_for_kids=True, rights_checked=True, content_checked=True)


@pytest.fixture
def db(tmp_path, monkeypatch):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)
    monkeypatch.setattr(studio, "SessionLocal", factory)

    def fake_render(episode, folder):
        report = {}
        for name in ("preview.mp4", "short-1.mp4", "short-2.mp4"):
            (folder / name).write_bytes(b"test")
            report[name] = dict(bytes=4, sha256=hashlib.sha256(b"test").hexdigest())
        return report

    monkeypatch.setattr(studio, "render", fake_render)
    studio.produce("test", tmp_path)
    with factory() as session:
        yield session
    engine.dispose()


def test_story(db):
    episode = studio.plan(db, "test")
    assert len(episode.scenes) == 15
    assert len({c["title"] for c in episode.metadata_json["candidates"]}) == 10
    assert len(episode.script.splitlines()) == 15
    assert studio.plan(db, "another").title != episode.title
    assert db.query(Character).count() == 3


def test_replay(db, tmp_path):
    studio.produce("test", tmp_path)
    assert db.query(Episode).count() == 1
    assert len((tmp_path / "test" / "events.jsonl").read_text().splitlines()) == 2


@pytest.mark.parametrize("flag", list(CHECKS))
def test_checklist(db, flag):
    with pytest.raises(PermissionError):
        studio.review(db, "test", "approve", **{**CHECKS, flag: False})


def test_tampering(db, tmp_path):
    (tmp_path / "test" / "short-1.mp4").write_bytes(b"edited")
    with pytest.raises(ValueError):
        studio.review(db, "test", "approve", **CHECKS)


def test_revise(db):
    assert studio.review(db, "test", "revise", **CHECKS) == "REVISION_REQUIRED"
    with pytest.raises(PermissionError):
        simulate(db, "test", FUTURE)


def test_rehearsal(db):
    with pytest.raises(PermissionError):
        simulate(db, "test", FUTURE)
    studio.review(db, "test", "approve", **CHECKS)
    assert simulate(db, "test", FUTURE, True) == "MOCK_FAILED"
    assert simulate(db, "test", FUTURE) == "MOCK_VALIDATED"
    with pytest.raises(ValueError):
        simulate(db, "test", FUTURE)


@pytest.mark.parametrize("invalid", [datetime.now(), FUTURE - timedelta(days=2)])
def test_times(db, invalid):
    with pytest.raises(ValueError):
        simulate(db, "test", invalid)


def test_path(tmp_path):
    with pytest.raises(ValueError):
        studio.produce("../escape", tmp_path)


def test_retry(db, tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(studio, "render", lambda *args: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            studio.produce("retry", tmp_path)
    assert studio.produce("retry", tmp_path)["preview.mp4"]["bytes"] == 4


def test_notifications_and_analytics(db):
    from packages.operations import summary

    data = summary(db)
    assert len(data["notifications"]) == 2
    assert not any(item["sent"] for item in data["notifications"])
    assert data["analytics"]["seconds_ready"] == 300
    assert data["analytics"]["cost_usd"] == 0


def test_daily_buffer(monkeypatch):
    from apps.worker import main
    from datetime import timedelta

    monkeypatch.setattr(main.settings, "scheduler_enabled", True)
    monkeypatch.setattr(main.settings, "recurring_production_enabled", True)
    monkeypatch.setattr(main, "render_video", lambda key: key)
    assert (
        main.daily_production()
        == "daily-" + (main.app.now().date() + timedelta(days=1)).isoformat()
    )
