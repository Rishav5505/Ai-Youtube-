"""Story generation and management service."""

import json
import uuid
from datetime import datetime
from difflib import SequenceMatcher
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.models import Episode, Character, Scene


class OriginalityChecker:
    """Check story originality against existing episodes."""

    def __init__(self, db: Session):
        self.db = db

    def check_title_similarity(self, title: str, existing_titles: list[str]) -> float:
        """Return max similarity ratio (0-1) against existing titles."""
        if not existing_titles:
            return 0.0
        return max(
            SequenceMatcher(None, title.lower(), t.lower()).ratio()
            for t in existing_titles
        )

    def get_existing_titles(self) -> list[str]:
        """Fetch all existing episode titles."""
        return self.db.scalars(select(Episode.title)).all()

    def is_original(self, title: str, synopsis: str, threshold: float = 0.75) -> dict:
        """Check if story is original. Return dict with verdict and details."""
        existing_titles = self.get_existing_titles()
        similarity = self.check_title_similarity(title, existing_titles)

        return {
            "is_original": similarity < threshold,
            "similarity_score": similarity,
            "closest_match": self._find_closest_match(title, existing_titles),
            "threshold": threshold,
        }

    def _find_closest_match(self, title: str, existing_titles: list[str]) -> Optional[str]:
        """Find the most similar existing title."""
        if not existing_titles:
            return None
        similarities = [
            (t, SequenceMatcher(None, title.lower(), t.lower()).ratio())
            for t in existing_titles
        ]
        return max(similarities, key=lambda x: x[1])[0] if similarities else None


class StoryGenerationService:
    """Generate story ideas for episodes."""

    # Cast for Finn universe
    CAST = {
        "Finn": {"species": "fox", "color": "#fa884e"},
        "Luna": {"species": "owl", "color": "#aba4fa"},
        "Milo": {"species": "mouse", "color": "#68ded2"},
    }

    # Story seeds (item, goal)
    STORY_IDEAS = [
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

    def __init__(self, db: Session):
        self.db = db
        self.checker = OriginalityChecker(db)

    def generate_candidates(self, count: int = 10) -> list[dict]:
        """Generate story candidates ranked by originality."""
        candidates = []
        existing_titles = self.checker.get_existing_titles()

        for item, goal in self.STORY_IDEAS[:count]:
            title = f"The Little Fox and the {item}"
            synopsis = self._create_synopsis(item, goal)

            originality = self.checker.is_original(title, synopsis)

            candidates.append({
                "title": title,
                "synopsis": synopsis,
                "item": item,
                "goal": goal,
                "originality": originality,
                "themes": ["Friendship", "Courage", "Generosity"],
            })

        # Rank by originality score (highest first)
        candidates.sort(
            key=lambda c: c["originality"]["similarity_score"],
            reverse=False
        )

        return candidates

    def _create_synopsis(self, item: str, goal: str) -> str:
        """Create a synopsis from item and goal."""
        return f"Finn discovers a mysterious {item} and must learn when to share its magic. Through acts of kindness with Luna and Milo, the trio discovers that true power lies in generosity—as they work together to {goal}."

    def create_episode_from_story(
        self,
        channel_id: int,
        title: str,
        synopsis: str,
        item: str,
        goal: str,
        target_audience: str = "kids_6_12",
    ) -> Episode:
        """Create an Episode from approved story candidate."""
        episode_id = str(uuid.uuid4())

        episode = Episode(
            episode_id=episode_id,
            channel_id=channel_id,
            title=title,
            synopsis=synopsis,
            target_audience=target_audience,
            status="STORY_APPROVED",
            is_draft=True,
            requires_human_approval=True,
            metadata_json={"item": item, "goal": goal},
        )

        self.db.add(episode)
        self.db.commit()
        self.db.refresh(episode)

        return episode

    def generate_script(self, episode_id: str, character_names: list[str]) -> str:
        """Generate dialogue script for episode."""
        dialogue_lines = [
            f"{character_names[0]}: Something is blinking under the ferns. Look!",
            f"{character_names[1]}: A magic item! I thought those were only in stories.",
            f"{character_names[0]}: It went dark when I tucked it in my bag.",
            f"{character_names[2]}: Here, have my scarf. The wind is getting cold.",
            f"{character_names[1]}: Two sparks when {character_names[2]} shared! But where did they go?",
            f"{character_names[0]}: If I keep the magic, I can always find my way.",
            f"{character_names[1]}: And what about the friend who gave you the scarf?",
            f"{character_names[0]}: {character_names[2]}, catch! The magic is yours!",
            f"{character_names[2]}: It's lighting up every pine needle!",
            f"{character_names[1]}: Now we can help everyone.",
            f"{character_names[0]}: Funny. I gave the magic away. Now we all have it.",
        ]

        return "\n".join(dialogue_lines)
