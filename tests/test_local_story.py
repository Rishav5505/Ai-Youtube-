import json
import pytest
from packages import local_story as studio
from apps.api.models import Episode, Character


def test_local_planner(temp_db, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    doc = dict(
        title="The Droplets",
        premise="Look through rain",
        shots=[
            dict(
                speaker=name,
                dialogue=line,
                action="Watch fireflies and rainbow droplets above the paper clip. " + line,
                camera="dolly",
                setting="garden",
                emotion="curious",
            )
            for name, line in zip(
                ["Finn", "Milo", "Finn", "Luna"],
                ["Look at that!", "I can't see.", "Try my spot.", "There it is!"],
            )
        ],
    )
    monkeypatch.setattr(
        studio,
        "local_script",
        lambda prompt, schema=None: json.dumps(doc) if schema else "sunlight",
    )
    result = studio.generate(temp_db, "a")
    assert len(result["research"]["sources"]) >= 3
    assert temp_db.query(Character).count() == 3
    assert len(temp_db.query(Episode).one().scenes) == 4
    assert "Lip sync" in result["storyboard"][0]["video_prompt"]
    assert "/moonwood/Finn.png" in result["storyboard"][0]["image_prompt"]
    revision = studio.Story.model_validate(doc)
    revision.shots[0].dialogue = "Watch that droplet!"
    revised = studio.revise(temp_db, "a", revision)
    assert revised["research"]["editorial_revision"]
    assert temp_db.query(Episode).one().scenes[0].dialogue[0]["text"] == "Watch that droplet!"
    for key in ("a", "duplicate", "../invalid"):
        with pytest.raises(ValueError):
            studio.generate(temp_db, key)
    assert temp_db.query(Episode).count() == 1


def test_unavailable_has_no_fallback(temp_db, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    def down(*args):
        raise ConnectionError

    monkeypatch.setattr(studio, "local_script", down)
    with pytest.raises(ConnectionError):
        studio.generate(temp_db, "offline")
    assert temp_db.query(Episode).count() == 0
