import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Patch(Base):
    __tablename__ = "patches"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    location_id = Column(String(36), ForeignKey("affected_locations.id"), nullable=False)
    original_code = Column(Text, nullable=False)
    patched_code = Column(Text, nullable=False)
    unified_diff = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    llm_model = Column(String(100), nullable=False, default="claude-3-5-sonnet")
    llm_prompt = Column(Text, nullable=True)
    llm_response_raw = Column(Text, nullable=True)
    syntax_valid = Column(Boolean, default=False)
    tests_pass = Column(Boolean, nullable=True)
    tests_run = Column(Boolean, default=False)
    minimal_diff = Column(Boolean, default=False)
    lines_changed = Column(Integer, nullable=True)
    confidence_score = Column(Float, default=0.0)
    status = Column(String(50), nullable=False, default="generated")  # generated, validated, applied, failed, needs_review
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    location = relationship("AffectedLocation", back_populates="patches")
