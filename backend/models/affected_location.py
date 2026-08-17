import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class AffectedLocation(Base):
    __tablename__ = "affected_locations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    breaking_change_id = Column(String(36), ForeignKey("breaking_changes.id"), nullable=False)
    file_path = Column(String(500), nullable=False)
    line_number = Column(Integer, nullable=False)
    column_number = Column(Integer, nullable=True)
    end_line = Column(Integer, nullable=True)
    end_column = Column(Integer, nullable=True)
    code_snippet = Column(Text, nullable=False)
    context_before = Column(Text, nullable=True)  # JSON array of lines
    context_after = Column(Text, nullable=True)    # JSON array of lines
    enclosing_function = Column(String(200), nullable=True)
    enclosing_class = Column(String(200), nullable=True)
    import_alias = Column(String(100), nullable=True)
    detection_confidence = Column(Float, nullable=False, default=1.0)
    detection_method = Column(String(50), nullable=False, default="direct_match")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    breaking_change = relationship("BreakingChange", back_populates="affected_locations")
    patches = relationship("Patch", back_populates="location", cascade="all, delete-orphan")
