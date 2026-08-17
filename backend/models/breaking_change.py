import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class BreakingChange(Base):
    __tablename__ = "breaking_changes"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    dependency_id = Column(String(36), ForeignKey("dependencies.id"), nullable=False)
    change_type = Column(String(50), nullable=False)  # function_removed, function_renamed, etc.
    description = Column(Text, nullable=False)
    old_api = Column(Text, nullable=False)
    new_api = Column(Text, nullable=True)
    old_version = Column(String(50), nullable=False)
    new_version = Column(String(50), nullable=False)
    severity = Column(String(20), default="breaking")  # breaking, deprecation, behavioral
    changelog_url = Column(String(500), nullable=True)
    changelog_excerpt = Column(Text, nullable=True)
    migration_guide_url = Column(String(500), nullable=True)
    is_from_dataset = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    dependency = relationship("Dependency", back_populates="breaking_changes")
    affected_locations = relationship("AffectedLocation", back_populates="breaking_change", cascade="all, delete-orphan")
