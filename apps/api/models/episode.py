"""Episode, Character, and Scene models."""

from apps.api.database import utc_now

from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Boolean, Text, JSON, Float
from sqlalchemy.orm import relationship

from apps.api.database import Base


class Character(Base):
    """Original character design for ToonNova universe."""

    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, index=True)
    character_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    personality = Column(Text)
    visual_appearance = Column(JSON)  # Color palette, features, etc.
    voice_identifier = Column(String(255))
    reference_image_url = Column(String(500))
    visual_constraints = Column(JSON)  # Negative constraints, allowed variations
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    scenes = relationship("Scene", back_populates="characters", secondary="scene_characters")

    def __repr__(self):
        return f"<Character(id={self.id}, name={self.name}, character_id={self.character_id})>"


class Episode(Base):
    """Generated animation episode."""

    __tablename__ = "episodes"

    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(String(100), unique=True, nullable=False, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"), nullable=False)
    title = Column(String(255), nullable=False)
    synopsis = Column(Text)
    target_audience = Column(String(255))
    script = Column(Text)
    target_runtime_seconds = Column(Integer)
    estimated_cost_usd = Column(Float, default=0)
    actual_cost_usd = Column(Float, default=0)

    # Status: PLANNED, SCRIPT_READY, STORYBOARD_READY, BUDGET_PENDING, GENERATING,
    # EDITING, QUALITY_CHECK, REVIEW_PENDING, REVISION_REQUIRED, APPROVED,
    # PRIVATE_UPLOADED, SCHEDULED, PUBLISHED, FAILED, CANCELLED
    status = Column(String(50), default="PLANNED", index=True)

    # Content
    video_file_path = Column(String(500))
    video_file_size = Column(Integer)
    thumbnail_file_path = Column(String(500))
    metadata_json = Column("metadata", JSON)  # Custom metadata

    # YouTube
    youtube_video_id = Column(String(255), unique=True, nullable=True)
    publish_scheduled_at = Column(DateTime)
    published_at = Column(DateTime)

    # Flags
    is_draft = Column(Boolean, default=True)
    requires_human_approval = Column(Boolean, default=True)
    is_ai_generated = Column(Boolean, default=True)
    made_for_kids = Column(Boolean, default=False)

    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    channel = relationship("Channel", back_populates="episodes")
    scenes = relationship("Scene", back_populates="episode", cascade="all, delete-orphan")
    generation_jobs = relationship(
        "GenerationJob", back_populates="episode", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Episode(id={self.id}, episode_id={self.episode_id}, title={self.title})>"


class Scene(Base):
    """Individual scene within an episode."""

    __tablename__ = "scenes"

    id = Column(Integer, primary_key=True, index=True)
    scene_id = Column(String(100), nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=False)
    location = Column(String(255))
    camera_angle = Column(String(255))
    camera_movement = Column(String(255))
    lighting = Column(String(255))
    emotion = Column(String(255))
    action = Column(Text)
    narration = Column(Text)
    dialogue = Column(JSON)  # List of dialogue with character info
    image_prompt = Column(Text)
    video_prompt = Column(Text)
    negative_constraints = Column(JSON)
    transition = Column(String(100), default="cut")
    sound_effects = Column(JSON)
    music_mood = Column(String(100))
    estimated_cost_usd = Column(Float, default=0)
    actual_cost_usd = Column(Float, default=0)
    video_file_path = Column(String(500))
    generated_at = Column(DateTime)

    # Relationships
    characters = relationship("Character", secondary="scene_characters", back_populates="scenes")
    episode = relationship("Episode", back_populates="scenes")
    generation_jobs = relationship(
        "GenerationJob", back_populates="scene", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<Scene(id={self.id}, scene_id={self.scene_id}, "
            f"episode_id={self.episode_id}, sequence={self.sequence_number})>"
        )


class Subtitle(Base):
    """Subtitle tracks for episodes."""

    __tablename__ = "subtitles"

    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    language = Column(String(10), default="en")
    subtitle_format = Column(String(10), default="srt")  # srt, vtt
    file_path = Column(String(500))
    content = Column(Text)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    def __repr__(self):
        return (
            f"<Subtitle(id={self.id}, episode_id={self.episode_id}, "
            f"language={self.language})>"
        )


# Association table for Scene-Character many-to-many relationship
from sqlalchemy import Table

scene_characters = Table(
    "scene_characters",
    Base.metadata,
    Column("scene_id", Integer, ForeignKey("scenes.id"), primary_key=True),
    Column("character_id", Integer, ForeignKey("characters.id"), primary_key=True),
)
