"""User and Channel models."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    """User account."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    channels = relationship("Channel", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, name={self.name})>"


class Channel(Base):
    """YouTube channel linked to a user."""

    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    youtube_channel_id = Column(String(255), unique=True, nullable=False, index=True)
    channel_name = Column(String(255), nullable=False)
    channel_description = Column(String(1000))
    channel_tagline = Column(String(500))
    target_audience = Column(String(255))
    is_active = Column(Boolean, default=True)
    oauth_token = Column(String(500))  # Stored securely in production
    oauth_refresh_token = Column(String(500))
    oauth_expires_at = Column(DateTime)
    metadata = Column(JSON)  # Store custom channel metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="channels")
    episodes = relationship("Episode", back_populates="channel", cascade="all, delete-orphan")

    def __repr__(self):
        return (
            f"<Channel(id={self.id}, youtube_channel_id={self.youtube_channel_id}, "
            f"channel_name={self.channel_name})>"
        )
