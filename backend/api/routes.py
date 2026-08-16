from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl

from backend.database import get_db
from backend.models.scan import Scan
from backend.modules.dependency_scanner import DependencyScanner

router = APIRouter(prefix="/api")

class ScanCreateRequest(BaseModel):
    repo_url: str

class ScanResponse(BaseModel):
    id: str
    repo_url: str
    repo_name: str
    status: str
    total_deps: int
    total_breaking: int
    total_locations: int
    total_patches: int

@router.get("/health")
def health_check():
    return {"status": "ok", "app": "APIDoctor v1.0"}

@router.post("/scans", response_model=ScanResponse)
def create_scan(req: ScanCreateRequest, db: Session = Depends(get_db)):
    repo_url_str = req.repo_url.rstrip("/")
    parts = repo_url_str.split("/")
    repo_name = f"{parts[-2]}/{parts[-1]}" if len(parts) >= 2 else repo_url_str

    scan = Scan(
        repo_url=req.repo_url,
        repo_name=repo_name,
        status="pending"
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    return ScanResponse(
        id=scan.id,
        repo_url=scan.repo_url,
        repo_name=scan.repo_name,
        status=scan.status,
        total_deps=scan.total_deps,
        total_breaking=scan.total_breaking,
        total_locations=scan.total_locations,
        total_patches=scan.total_patches
    )

@router.get("/scans", response_model=List[ScanResponse])
def list_scans(db: Session = Depends(get_db)):
    scans = db.query(Scan).order_by(Scan.created_at.desc()).all()
    return [
        ScanResponse(
            id=s.id,
            repo_url=s.repo_url,
            repo_name=s.repo_name,
            status=s.status,
            total_deps=s.total_deps,
            total_breaking=s.total_breaking,
            total_locations=s.total_locations,
            total_patches=s.total_patches
        )
        for s in scans
    ]

@router.get("/scans/{scan_id}", response_model=ScanResponse)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanResponse(
        id=scan.id,
        repo_url=scan.repo_url,
        repo_name=scan.repo_name,
        status=scan.status,
        total_deps=scan.total_deps,
        total_breaking=scan.total_breaking,
        total_locations=scan.total_locations,
        total_patches=scan.total_patches
    )
