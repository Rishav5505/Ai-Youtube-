"""YouTube-specific models."""

from apps.api.database import utc_now

from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import relationship

from apps.api.database import Base


class YouTubeUpload(Base):
    """Track YouTube uploads and publishing state."""

    __tablename__ = "youtube_uploads"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String(255), unique=True, nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    channel_id = Column(Integer, ForeignKey("channels.id"), nullable=False)
    youtube_video_id = Column(String(255), unique=True, nullable=True, index=True)
    upload_type = Column(String(50))  # long_video, short_1, short_2
    status = Column(String(50), default="PENDING")  # PENDING, UPLOADING, UPLOADED, SCHEDULED, PUBLISHED, FAILED
    privacy_status = Column(String(50), default="private")  # private, unlisted, public
    title = Column(String(255))
    description = Column(Text)
    tags = Column(JSON)
    category_id = Column(String(50))
    made_for_kids = Column(Boolean, default=False)
    enable_content_rating = Column(Boolean, default=False)
    enable_auto_monetization = Column(Boolean, default=False)
    ai_disclosure_enabled = Column(Boolean, default=False)
    thumbnail_url = Column(String(500))
    scheduled_publish_time = Column(DateTime)
    upload_progress_percent = Column(Integer, default=0)
    upload_session_id = Column(String(255))
    error_code = Column(String(100))
    error_message = Column(Text)
    metadata_json = Column("metadata", JSON)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    uploaded_at = Column(DateTime)
    published_at = Column(DateTime)

    # Relationships
    episode = relationship("Episode")
    channel = relationship("Channel")

    def __repr__(self):
        return (
            f"<YouTubeUpload(id={self.id}, upload_id={self.upload_id}, "
            f"status={self.status}, youtube_video_id={self.youtube_video_id})>"
        )
