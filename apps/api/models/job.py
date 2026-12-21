"""Job tracking models for generation and provider requests."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Float, JSON, Text
from sqlalchemy.orm import relationship

from database import Base


class GenerationJob(Base):
    """Track generation jobs for episodes and scenes."""

    __tablename__ = "generation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), unique=True, nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"))
    scene_id = Column(Integer, ForeignKey("scenes.id"))
    job_type = Column(String(50), nullable=False)  # story, storyboard, video, audio, etc.
    status = Column(String(50), default="PENDING", index=True)  # PENDING, RUNNING, COMPLETED, FAILED
    provider = Column(String(100), nullable=False)  # openai, gemini, runway, etc.
    provider_job_id = Column(String(255), unique=True, nullable=True)
    input_params = Column(JSON)
    output = Column(JSON)
    error_message = Column(Text)
    estimated_cost_usd = Column(Float, default=0)
    actual_cost_usd = Column(Float, default=0)
    attempts = Column(Integer, default=1)
    max_attempts = Column(Integer, default=3)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    episode = relationship("Episode", back_populates="generation_jobs")
    scene = relationship("Scene", back_populates="generation_jobs")
    provider_requests = relationship(
        "ProviderRequest", back_populates="generation_job", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<GenerationJob(id={self.id}, job_id={self.job_id}, "
            f"status={self.status}, provider={self.provider})>"
        )


class ProviderRequest(Base):
    """Track individual provider API requests for cost and retry management."""

    __tablename__ = "provider_requests"

    id = Column(Integer, primary_key=True, index=True)
    generation_job_id = Column(Integer, ForeignKey("generation_jobs.id"), nullable=False)
    provider = Column(String(100), nullable=False)
    model_id = Column(String(255))
    provider_request_id = Column(String(255), unique=True, index=True)
    endpoint = Column(String(255))
    status = Column(String(50), default="PENDING")  # PENDING, SUBMITTED, RUNNING, COMPLETED, FAILED
    usage_quantity = Column(Float)  # e.g., tokens, seconds, images
    usage_unit = Column(String(50))  # tokens, seconds, images
    estimated_cost_usd = Column(Float, default=0)
    actual_cost_usd = Column(Float, default=0)
    currency = Column(String(10), default="USD")
    input_params = Column(JSON)
    response_data = Column(JSON)
    error_code = Column(String(100))
    error_message = Column(Text)
    submitted_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    generation_job = relationship("GenerationJob", back_populates="provider_requests")

    def __repr__(self):
        return (
            f"<ProviderRequest(id={self.id}, provider={self.provider}, "
            f"status={self.status}, provider_request_id={self.provider_request_id})>"
        )
