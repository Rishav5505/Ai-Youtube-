"""Offline contract tests only. No real credentials or remote requests."""
from unittest.mock import Mock
from hashlib import sha256
import pytest
from providers import production as p
from apps.api.models import GenerationJob
from packages.story import plan


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(
        p.requests.sessions.Session, "send", Mock(side_effect=AssertionError("network forbidden"))
    )


def test_blocked():
    for fn in (
        lambda: p.runway("draw"),
        lambda: p.runway("move", "missing.png", True),
        lambda: p.cloud_speech("hello"),
        lambda: p.youtube_client("missing.json"),
    ):
        with pytest.raises(PermissionError):
            fn()


def test_ollama(monkeypatch):
    post = Mock()
    post.return_value.json.return_value = {"response": "hello"}
    monkeypatch.setattr(p.requests.Session, "post", post)
    assert p.local_script("draft") == "hello"
    assert post.call_args.args[0].startswith("http://127.0.0.1:11434/")


@pytest.mark.parametrize("animate", [False, True])
def test_runway(monkeypatch, tmp_path, animate):
    png = tmp_path / "ref.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\n")
    post, get = Mock(), Mock()
    post.return_value.json.return_value = {"id": "example"}
    get.return_value.json.return_value = {"status": "SUCCEEDED", "output": ["fixture"]}
    monkeypatch.setattr(p.requests, "post", post)
    monkeypatch.setattr(p.requests, "get", get)
    monkeypatch.setattr(p.time, "sleep", Mock())
    monkeypatch.setattr(p, "require_approval", Mock())
    monkeypatch.setenv("RUNWAYML_API_SECRET", "dummy")
    assert p.runway("test", png, animate) == "fixture"
    body = post.call_args.kwargs["json"]
    assert ("promptImage" if animate else "referenceImages") in body
    assert post.call_count == 1


def test_cloud(monkeypatch):
    post = Mock()
    post.return_value.json.return_value = {"audioContent": "UklGRg=="}
    monkeypatch.setattr(p.requests, "post", post)
    monkeypatch.setattr(p, "require_approval", Mock())
    monkeypatch.setenv("GOOGLE_ACCESS_TOKEN", "dummy")
    assert p.cloud_speech("hi") == b"RIFF"


def test_oauth(monkeypatch):
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient import discovery

    fake = Mock()
    monkeypatch.setattr(InstalledAppFlow, "from_client_secrets_file", fake)
    monkeypatch.setattr(discovery, "build", Mock())
    monkeypatch.setattr(p, "require_approval", Mock())
    p.youtube_client("fixture")
    assert fake.call_args.kwargs["scopes"] == ["https://www.googleapis.com/auth/youtube.upload"]
    assert fake.return_value.run_local_server.call_args.kwargs["host"] == "127.0.0.1"


def test_private_only(temp_db, tmp_path, monkeypatch):
    episode = plan(temp_db, "fixture")
    path = tmp_path / "pilot.mp4"
    path.write_bytes(b"synthetic fixture")
    episode.video_file_path = str(path)
    job = GenerationJob(
        job_id="fixture",
        episode=episode,
        provider="local-piper",
        job_type="video",
        output={path.name: {"sha256": sha256(path.read_bytes()).hexdigest()}},
    )
    temp_db.add(job)
    temp_db.commit()
    client = Mock()
    with pytest.raises(PermissionError):
        p.upload_private(temp_db, "fixture", client)
    episode.status = "APPROVED"
    with pytest.raises(PermissionError):
        p.upload_private(temp_db, "fixture", client)
    client.videos.assert_not_called()
    monkeypatch.setattr(p, "require_approval", Mock())
    from googleapiclient import http

    monkeypatch.setattr(http, "MediaFileUpload", Mock())
    insert = client.videos.return_value.insert
    insert.return_value.next_chunk.side_effect = [(None, None), (None, {"id": "offline"})]
    assert p.upload_private(temp_db, "fixture", client) == "offline"
    assert insert.call_args.kwargs["body"]["status"] == dict(
        privacyStatus="private", selfDeclaredMadeForKids=True, containsSyntheticMedia=True
    )
    assert insert.call_args.kwargs["notifySubscribers"] is False
