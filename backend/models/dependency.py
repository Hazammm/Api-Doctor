import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Dependency(Base):
    __tablename__ = "dependencies"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    scan_id = Column(String(36), ForeignKey("scans.id"), nullable=False)
    name = Column(String(200), nullable=False)
    pinned_version = Column(String(50), nullable=True)
    version_specifier = Column(String(100), nullable=True)
    latest_version = Column(String(50), nullable=True)
    source_file = Column(String(300), nullable=False)
    source_line = Column(Integer, nullable=True)
    has_update = Column(Boolean, default=False)
    has_breaking_change = Column(Boolean, default=False)
    pypi_url = Column(String(500), nullable=True)
    repo_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    scan = relationship("Scan", back_populates="dependencies")
    breaking_changes = relationship("BreakingChange", back_populates="dependency", cascade="all, delete-orphan")
