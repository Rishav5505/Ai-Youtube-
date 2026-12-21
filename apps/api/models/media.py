"""Media asset and quality tracking models."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Float, JSON, Text, Boolean
from sqlalchemy.orm import relationship

from database import Base


class Media(Base):
    """Media assets generated for episodes."""

    __tablename__ = "media"

    id = Column(Integer, primary_key=True, index=True)
    media_id = Column(String(255), unique=True, nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"))
    asset_type = Column(String(50), nullable=False)  # video, audio, image, subtitle, etc.
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer)
    file_format = Column(String(50))
    duration_seconds = Column(Float)
    width = Column(Integer)
    height = Column(Integer)
    aspect_ratio = Column(String(20))
    codec = Column(String(50))
    bitrate_kbps = Column(Float)
    checksum = Column(String(255), unique=True)  # SHA256 for deduplication
    source = Column(String(100))  # provider name or "local"
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    episode = relationship("Episode")
    licenses = relationship("MediaLicense", back_populates="media", cascade="all, delete-orphan")

    def __repr__(self):
        return (
            f"<Media(id={self.id}, media_id={self.media_id}, "
            f"asset_type={self.asset_type})>"
        )


class MediaLicense(Base):
    """License information for media assets."""

    __tablename__ = "media_licenses"

    id = Column(Integer, primary_key=True, index=True)
    media_id = Column(Integer, ForeignKey("media.id"), nullable=False)
    license_type = Column(String(100))  # CC-BY, CC-BY-SA, Commercial, etc.
    provider = Column(String(100))  # Source provider
    acquisition_date = Column(DateTime)
    expiration_date = Column(DateTime)
    commercial_use_allowed = Column(Boolean, default=False)
    attribution_required = Column(Boolean, default=False)
    attribution_text = Column(String(500))
    license_url = Column(String(500))
    license_document_path = Column(String(500))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    media = relationship("Media", back_populates="licenses")

    def __repr__(self):
        return (
            f"<MediaLicense(id={self.id}, media_id={self.media_id}, "
            f"license_type={self.license_type})>"
        )


class Quality(Base):
    """Quality assessment reports for episodes and scenes."""

    __tablename__ = "quality_reports"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(String(255), unique=True, nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"))
    asset_type = Column(String(50))  # video, audio, subtitle, thumbnail, etc.
    check_type = Column(String(50))  # technical, creative, compliance
    overall_score = Column(Float)  # 0-100
    passed = Column(Boolean, default=False)
    findings = Column(JSON)  # List of findings with severity
    recommendations = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return (
            f"<Quality(id={self.id}, report_id={self.report_id}, "
            f"overall_score={self.overall_score})>"
        )
