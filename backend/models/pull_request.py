import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class PullRequest(Base):
    __tablename__ = "pull_requests"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    scan_id = Column(String(36), ForeignKey("scans.id"), nullable=False, unique=True)
    pr_number = Column(Integer, nullable=False)
    pr_url = Column(String(500), nullable=False)
    pr_api_url = Column(String(500), nullable=True)
    branch_name = Column(String(200), nullable=False)
    base_branch = Column(String(200), nullable=False, default="main")
    commit_sha = Column(String(64), nullable=False)
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    files_changed = Column(Integer, nullable=False, default=0)
    additions = Column(Integer, nullable=False, default=0)
    deletions = Column(Integer, nullable=False, default=0)
    patches_applied = Column(Integer, nullable=False, default=0)
    patches_skipped = Column(Integer, default=0)
    status = Column(String(50), nullable=False, default="open")  # open, merged, closed, error
    github_status = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    scan = relationship("Scan", back_populates="pull_request")
