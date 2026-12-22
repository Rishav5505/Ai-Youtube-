"""Native offline preproduction. No cloud or template fallback."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import time
from typing import Literal

from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select

from apps.api.database import init_db, SessionLocal
from apps.api.models import Character, Channel, Episode, Scene, User

CAST = json.loads(Path(__file__).with_name("moonwood_cast.json").read_text())
from providers.production import local_script


class Shot(BaseModel):
    speaker: Literal["Finn", "Luna", "Milo"]
    dialogue: str = Field(min_length=3, max_length=82)
    action: str = Field(min_length=5, max_length=110)
    emotion: str = Field(max_length=28)
    camera: str = Field(max_length=45)
    setting: str = Field(max_length=40)


class Story(BaseModel):
    title: str
    premise: str = Field(max_length=180)
    shots: list[Shot] = Field(min_length=4, max_length=8)


def words(text):
    return re.findall("[a-z]+", text.lower())


def research(db):
    history = list(db.scalars(select(Episode)))
    corpus = Path("data/research")
    corpus.mkdir(parents=True, exist_ok=True)
    notes = {"nature": Path(__file__).with_name("nature.txt").read_text(encoding="utf8")}
    notes.update(
        {
            p.name: p.read_text(encoding="utf8")[:900]
            for p in sorted(corpus.glob("*.txt"))[:6]
            if p.stem != "nature"
        }
    )
    # Rank the local source index by novelty relative to the episode catalogue.
    seen = set(words(" ".join((e.title + " " + (e.synopsis or "")) for e in history)))
    findings = []
    for filename, body in notes.items():
        for line in body.splitlines():
            fact, _, source = line.partition("https://")
            terms = {w for w in words(fact) if len(w) > 4}
            if terms:
                findings.append(
                    dict(
                        note=fact.strip(),
                        source=("https://" + source if source else filename),
                        novelty=len(terms - seen) / len(terms),
                    )
                )
    notes = sorted(findings, key=lambda x: x["novelty"], reverse=True)[:5]
    prior = Counter(
        w
        for e in history
        if e.status != "REVISION_REQUIRED"
        for w in words(e.title + " " + (e.synopsis or ""))
        if len(w) > 4
    )
    return history, dict(
        sources=notes, frequent=prior.most_common(12), titles=[e.title for e in history[-15:]]
    )


def similarity(a, b):
    aa, bb = words(a), words(b)
    if not aa or not bb:
        return 0

    def grams(x):
        return set(zip(x, x[1:], x[2:]))

    x, y = grams(aa), grams(bb)
    return max(
        len(x & y) / max(1, min(len(x), len(y))),
        SequenceMatcher(None, aa, bb, autojunk=False).ratio(),
    )


def generate(db, key):
    if not re.fullmatch("[a-z0-9-]{1,50}", key):
        raise ValueError("Invalid id")
    if db.scalar(select(Episode).filter_by(episode_id=key)):
        raise ValueError("Episode already exists")
    history, report = research(db)
    start = time.monotonic()
    facts = [f["note"] for f in report["sources"]]
    if not facts:
        raise ValueError("No research notes")
    banned = {term for term, count in report["frequent"] if count >= 2} - {
        "little",
        "friends",
        "friend",
        "forest",
        "together",
        "their",
        "adventure",
    }
    fact = max(
        facts,
        key=lambda note: len(
            set(words(note)) - set(words(" ".join(e.script or "" for e in history)))
        ),
    )
    topics = local_script(
        "Write a short English cartoon screenplay in exactly six lines. Two friends, Finn the fox and Milo the mouse. "
        "Both friends want something, but they disagree how to get it. They try, fail, and succeed together. End on a joke. "
        "Each line has a physical action in parentheses, the speaker's name, then the actual words they speak in first person. "
        "Keep each line under eight spoken words. No narrator. Topic: " + fact
    )
    for attempt in range(3):
        prompt = (
            "Convert this English screenplay into a storyboard. Keep the spoken words in dialogue, without names or stage directions. "
            "The speaker field identifies who speaks. The action field describes visible movement rather than speaking. "
            "Use exactly six shots. Set camera, emotion and setting to short phrases. Make the ending satisfying. "
            "The title should mention the phenomenon in the following fact: "
            + fact
            + " Screenplay: "
            + topics
        )
        try:
            story = Story.model_validate_json(local_script(prompt, Story.model_json_schema()))
        except ValidationError:
            continue
        script = "\n".join(s.speaker + ": " + s.dialogue for s in story.shots)
        score = max(
            (
                max(similarity(script, e.script or ""), similarity(story.title, e.title))
                for e in history
            ),
            default=0,
        )
        content = words(
            story.title
            + " "
            + story.premise
            + " "
            + script
            + " "
            + " ".join(s.action for s in story.shots)
        )
        anchors = {w for w in words(fact) if len(w) > 4} - {
            "small",
            "thanks",
            "their",
            "together",
            "depends",
            "position",
            "relative",
        }
        grounded = any(w.rstrip("s") in {c.rstrip("s") for c in content} for w in anchors)
        repeated = {term for term in banned if content.count(term) >= 2}
        print(
            "Candidate",
            story.title,
            "grounding",
            grounded,
            "repeat",
            repeated,
            "similarity",
            score,
            flush=True,
        )
        if (
            grounded
            and all(
                len(words(s.action)) >= 3
                and not re.search(r"\b(says|asks|replies)\W*$", s.action, re.I)
                and s.speaker.lower() not in words(s.dialogue)
                for s in story.shots
            )
            and max(len(words(s.dialogue)) for s in story.shots) <= 15
            and not repeated
            and score < 0.76
            and len({tuple(words(s.dialogue)) for s in story.shots}) == len(story.shots)
            and len({s.speaker for s in story.shots}) >= 2
            and len({s.action.lower() for s in story.shots}) == len(story.shots)
        ):
            break
    else:
        raise ValueError("No draft passed source, dialogue and originality checks")
    report.update(
        topics=topics,
        chosen_fact=fact,
        max_similarity=score,
        seconds=round(time.monotonic() - start, 2),
        model="qwen2.5:1.5b",
    )
    channel = db.scalar(select(Channel).filter_by(youtube_channel_id="local-production"))
    if not channel:
        channel = Channel(
            user=User(name="Local production", email="pilot@example.invalid"),
            youtube_channel_id="local-production",
            channel_name="ToonNova",
        )
    episode = Episode(
        episode_id=key,
        title=story.title,
        channel=channel,
        script=script,
        synopsis=story.premise,
        status="STORYBOARD_READY",
        made_for_kids=True,
        metadata_json=report,
    )
    db.add(episode)
    return store_shots(db, episode, story)


def revise(db, key, story):
    episode = db.scalar(select(Episode).filter_by(episode_id=key))
    if (
        not episode
        or episode.status != "STORYBOARD_READY"
        or not (episode.metadata_json or {}).get("model")
    ):
        raise ValueError("Only unrendered local story drafts may be revised")
    script = "\n".join(s.speaker + ": " + s.dialogue for s in story.shots)
    other = db.scalars(select(Episode).where(Episode.episode_id != key))
    score = max(
        (max(similarity(script, e.script or ""), similarity(story.title, e.title)) for e in other),
        default=0,
    )
    if score >= 0.76 or len({tuple(words(s.dialogue)) for s in story.shots}) != len(story.shots):
        raise ValueError("Duplicate editorial revision")
    episode.metadata_json = {
        **episode.metadata_json,
        "editorial_revision": True,
        "revision_similarity": score,
    }
    episode.title = story.title
    episode.synopsis = story.premise
    episode.script = script
    episode.scenes.clear()
    db.flush()
    return store_shots(db, episode, story)


def store_shots(db, episode, story):
    key = episode.episode_id
    board = []
    cast = {c.character_id: c for c in db.scalars(select(Character))}
    for i, shot in enumerate(story.shots, 1):
        name = shot.speaker
        design = CAST[name]
        animal, color = design["species"], "#" + design["coat"]
        character = cast.get(name)
        if not character:
            character = Character(
                character_id=name,
                name=name,
                description=animal,
                visual_appearance=dict(color=color),
            )
            cast[name] = character
        character.visual_appearance = {**(character.visual_appearance or {}), "moonwood": design}
        character.reference_image_url = f"/moonwood/{name}.png"
        image = f"{shot.setting}. {name}, {color} {animal}, {design['features']}, #{design['tunic']} tunic, #{design['scarf']} scarf, {shot.emotion}. Match {character.reference_image_url}."
        motion = f"{image} {shot.camera}. {shot.action} Lip sync: {shot.dialogue}"
        duration = round(max(2, len(shot.dialogue.split()) / 2.45 + 0.6), 2)
        episode.scenes.append(
            Scene(
                scene_id=f"{key}-{i}",
                sequence_number=i,
                duration_seconds=duration,
                location=shot.setting,
                emotion=shot.emotion,
                action=shot.action,
                camera_movement=shot.camera,
                characters=[character],
                dialogue=[dict(speaker=name, text=shot.dialogue)],
                image_prompt=image,
                video_prompt=motion,
            )
        )
        board.append(
            dict(**shot.model_dump(), image_prompt=image, video_prompt=motion, seconds=duration)
        )
    episode.target_runtime_seconds = round(sum(s["seconds"] for s in board))
    db.flush()
    return dict(
        title=story.title, script=episode.script, research=episode.metadata_json, storyboard=board
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("key")
    parser.add_argument("--revision", type=Path)
    args = parser.parse_args()
    if not re.fullmatch("[a-z0-9-]{1,50}", args.key):
        parser.error("Invalid key")
    init_db()
    with SessionLocal.begin() as db:
        result = (
            revise(
                db, args.key, Story.model_validate_json(args.revision.read_text(encoding="utf8"))
            )
            if args.revision
            else generate(db, args.key)
        )
        folder = Path("output") / args.key
        folder.mkdir(parents=True, exist_ok=True)
        (folder / ("revised.json" if args.revision else "storyboard.json")).write_text(
            json.dumps(result, indent=2), encoding="utf8"
        )
    latest = Path("output/latest-board.json")
    pending = folder / "dashboard.tmp"
    pending.write_text(json.dumps({k: result[k] for k in ("title", "storyboard")}), encoding="utf8")
    pending.replace(latest)
    print(result["title"], result["research"]["seconds"])
