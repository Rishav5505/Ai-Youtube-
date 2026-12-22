"""Storyboard generation from story outline."""

import json
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.models import Episode, Scene, Character


class StoryboardService:
    """Generate and manage storyboard scenes."""

    def __init__(self, db: Session):
        self.db = db

    def generate_storyboard(
        self,
        episode_id: str,
        num_scenes: int = 20,
    ) -> list[Scene]:
        """Generate scene storyboard for episode."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        scenes = self._create_default_scenes(episode, num_scenes)

        return scenes

    def _create_default_scenes(self, episode: Episode, count: int) -> list[Scene]:
        """Create default scenes for story template."""
        scenes = []

        scene_descriptions = [
            {
                "title": "Discovery",
                "description": "Finn finds a mysterious object under the ferns",
                "action": "Visual reveal of the magic item",
                "duration_seconds": 15,
            },
            {
                "title": "Curiosity",
                "description": "Luna and Milo gather to examine the discovery",
                "action": "Characters arrive and discuss",
                "duration_seconds": 20,
            },
            {
                "title": "Problem",
                "description": "The object has lost its magic/light",
                "action": "Realization and concern",
                "duration_seconds": 15,
            },
            {
                "title": "First Sharing",
                "description": "Milo offers help, magic sparks",
                "action": "Act of kindness triggers magic",
                "duration_seconds": 20,
            },
            {
                "title": "Journey Begins",
                "description": "Friends set off on adventure",
                "action": "Travel through forest",
                "duration_seconds": 30,
            },
            {
                "title": "Challenge",
                "description": "Obstacle or danger appears",
                "action": "Friends must work together",
                "duration_seconds": 25,
            },
            {
                "title": "Helping Others",
                "description": "They find someone who needs help",
                "action": "Show kindness to stranger",
                "duration_seconds": 20,
            },
            {
                "title": "Magic Grows",
                "description": "More magic appears as they help",
                "action": "Montage of kindness",
                "duration_seconds": 30,
            },
            {
                "title": "Sacrifice",
                "description": "Finn offers the magic to friend",
                "action": "Act of generosity",
                "duration_seconds": 15,
            },
            {
                "title": "Revelation",
                "description": "They discover magic is in friendship",
                "action": "Emotional realization",
                "duration_seconds": 20,
            },
            {
                "title": "Resolution",
                "description": "Friends celebrate together",
                "action": "Happy ending montage",
                "duration_seconds": 30,
            },
        ]

        for idx, desc in enumerate(scene_descriptions[:count], 1):
            scene_id = str(uuid.uuid4())

            scene = Scene(
                scene_id=scene_id,
                episode_id=episode.id,
                sequence_number=idx,
                duration_seconds=desc["duration_seconds"],
                action=desc["action"],
                image_prompt=f"{desc['title']}: {desc['description']}",
                camera_angle="wide",
                lighting="natural",
                emotion="adventure",
            )

            self.db.add(scene)
            scenes.append(scene)

        self.db.commit()

        return scenes

    def get_episode_storyboard(self, episode_id: str) -> list[Scene]:
        """Fetch all scenes for an episode."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        scenes = self.db.scalars(
            select(Scene).filter_by(episode_id=episode.id).order_by(Scene.sequence_number)
        ).all()

        return scenes

    def get_storyboard_json(self, episode_id: str) -> dict:
        """Export storyboard as JSON structure."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        scenes = self.get_episode_storyboard(episode_id)

        return {
            "episode_id": episode.episode_id,
            "title": episode.title,
            "total_duration_seconds": sum(s.duration_seconds or 0 for s in scenes),
            "scene_count": len(scenes),
            "scenes": [
                {
                    "scene_number": s.sequence_number,
                    "scene_id": s.scene_id,
                    "image_prompt": s.image_prompt,
                    "action": s.action,
                    "duration_seconds": s.duration_seconds,
                    "camera_angle": s.camera_angle,
                    "emotion": s.emotion,
                }
                for s in scenes
            ],
        }
