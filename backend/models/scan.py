from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime
from sqlalchemy.orm import relationship
from backend.database import Base
from backend.models.utils import generate_uuid


class Scan(Base):
    __tablename__ = "scans"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    repo_url = Column(String(500), nullable=False)
    repo_name = Column(String(200), nullable=False)
    repo_default_branch = Column(String(100), default="main")
    github_token_hash = Column(String(64), nullable=True)
    status = Column(String(50), nullable=False, default="pending")  # pending, scanning, monitoring, analyzing, patching, complete, error
    current_stage = Column(String(50), nullable=True)

    total_deps = Column(Integer, default=0)
    total_breaking = Column(Integer, default=0)
    total_locations = Column(Integer, default=0)
    total_patches = Column(Integer, default=0)
    total_valid_patches = Column(Integer, default=0)

    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    dependencies = relationship("Dependency", back_populates="scan", cascade="all, delete-orphan")
    pull_request = relationship("PullRequest", back_populates="scan", uselist=False, cascade="all, delete-orphan")
    pipeline_logs = relationship("PipelineLog", back_populates="scan", cascade="all, delete-orphan")
