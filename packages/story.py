"""Deterministic offline story planning for the demo channel."""
from difflib import SequenceMatcher
from sqlalchemy import select
from apps.api.models import Character, Channel, Episode, Scene, User
from providers.mock import authorize

CAST = {"Finn": ("fox", "#fa884e"), "Luna": ("owl", "#aba4fa"), "Milo": ("mouse", "#68ded2")}
IDEAS = [
    ("Lost Moon Lantern", "guide a lost friend home"),
    ("Whispering Kite", "send a warning across the valley"),
    ("Clockwork Seed", "wake a sleeping garden"),
    ("Silver Compass", "find a safe path through fog"),
    ("Pocket Rainbow", "restore a faded mural"),
    ("Humming Shell", "call the tide back"),
    ("Paper Bridge", "carry a letter over the river"),
    ("Cloud Bell", "bring rain to the orchard"),
    ("Glass Acorn", "save a family of squirrels"),
    ("Snow Drum", "lead a parade through a storm"),
]
LINES = [
    ("Finn", "Something is blinking under the ferns. Look!"),
    ("Luna", "A {item}! I thought those were only in stories."),
    ("Finn", "It went dark when I tucked it in my bag."),
    ("Milo", "Here, have my scarf. The wind is getting cold."),
    ("Luna", "Did you see that? A spark when Milo shared!"),
    ("Finn", "Then I'll give you half my apple."),
    ("Luna", "Two sparks! But where did Milo go?"),
    ("Milo", "Over here! I can't see the trail!"),
    ("Finn", "If I keep the magic, I can always find my way."),
    ("Luna", "And what about the friend who gave you his scarf?"),
    ("Finn", "Milo, catch! The {item} is yours!"),
    ("Milo", "It's lighting up every pine needle!"),
    ("Luna", "Now we can {goal}."),
    ("Milo", "Take my paw. We can walk together."),
    ("Finn", "Funny. I gave the magic away. Now we all have it."),
]


def plan(db, key):
    authorize()
    existing = db.scalar(select(Episode).filter_by(episode_id=key))
    if existing:
        return existing
    used = list(db.scalars(select(Episode.title)))
    choices = []
    for item, goal in IDEAS:
        title = "The Little Fox and the " + item
        similarity = max(
            (SequenceMatcher(None, title.lower(), t.lower()).ratio() for t in used), default=0
        )
        choices.append(dict(title=title, item=item, goal=goal, similarity=similarity))
    best = min(choices, key=lambda c: c["similarity"])
    if best["similarity"] >= 0.92:
        raise ValueError("No sufficiently distinct title remains")
    channel = db.scalar(select(Channel).filter_by(youtube_channel_id="offline-demo"))
    if not channel:
        channel = Channel(
            user=User(name="Local studio", email="studio@example.invalid"),
            youtube_channel_id="offline-demo",
            channel_name="Mock studio",
        )
    cast = {}
    for name, (animal, color) in CAST.items():
        cast[name] = db.scalar(select(Character).filter_by(character_id=name)) or Character(
            name=name, character_id=name, description=animal, visual_appearance={"color": color}
        )
    episode = Episode(
        episode_id=key,
        title=best["title"],
        channel=channel,
        made_for_kids=True,
        synopsis=best["goal"],
        target_runtime_seconds=300,
        status="STORYBOARD_READY",
        metadata_json=dict(candidates=choices, selection=best, source="offline story prompts"),
    )
    db.add(episode)
    for i, (speaker, line) in enumerate(LINES, 1):
        line = line.format(**best)
        episode.scenes.append(
            Scene(
                scene_id=f"{key}-{i}",
                sequence_number=i,
                duration_seconds=20,
                location=["Fern grove", "Pine trail", "Moonlit clearing"][(i - 1) // 5],
                characters=[cast[speaker]],
                dialogue=[dict(speaker=speaker, text=line)],
                narration=line,
            )
        )
    episode.script = "\n".join(f"{s.characters[0].name}: {s.narration}" for s in episode.scenes)
    db.flush()
    return episode
