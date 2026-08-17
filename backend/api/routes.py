import asyncio
import threading
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db, SessionLocal
from backend.models.scan import Scan
from backend.models.dependency import Dependency
from backend.models.breaking_change import BreakingChange
from backend.models.affected_location import AffectedLocation
from backend.models.patch import Patch
from backend.models.pull_request import PullRequest
from backend.models.pipeline_log import PipelineLog
from backend.modules.pipeline import PipelineOrchestrator
from backend.modules.pr_automator import PRAutomator
from backend.modules.evaluation import EvaluationEngine

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


# ── Pydantic schemas ──────────────────────────────────────────────

class ScanCreateRequest(BaseModel):
    repo_url: str


class PullRequestResponse(BaseModel):
    id: str
    scan_id: str
    pr_number: int
    pr_url: str
    branch_name: str
    title: str
    status: str


class ScanResponse(BaseModel):
    id: str
    repo_url: str
    repo_name: str
    status: str
    current_stage: Optional[str] = None
    total_deps: int
    total_breaking: int
    total_locations: int
    total_patches: int
    total_valid_patches: int
    error_message: Optional[str] = None
    duration_seconds: Optional[float] = None


class DependencyResponse(BaseModel):
    id: str
    name: str
    pinned_version: Optional[str] = None
    latest_version: Optional[str] = None
    has_update: bool
    has_breaking_change: bool
    source_file: str


class BreakingChangeResponse(BaseModel):
    id: str
    change_type: str
    description: str
    old_api: str
    new_api: Optional[str] = None
    old_version: str
    new_version: str
    severity: str


class AffectedLocationResponse(BaseModel):
    id: str
    file_path: str
    line_number: int
    code_snippet: str
    context_before: Optional[str] = None
    context_after: Optional[str] = None
    enclosing_function: Optional[str] = None
    enclosing_class: Optional[str] = None
    detection_confidence: float
    detection_method: str


class PatchResponse(BaseModel):
    id: str
    original_code: str
    patched_code: str
    explanation: Optional[str] = None
    confidence_score: float
    syntax_valid: bool
    status: str


class LogResponse(BaseModel):
    id: int
    stage: str
    level: str
    message: str
    timestamp: str


class ScanDetailResponse(BaseModel):
    scan: ScanResponse
    dependencies: List[DependencyResponse]
    breaking_changes: List[dict]  # nested: bc + locations + patches
    logs: List[LogResponse]


class DashboardStatsResponse(BaseModel):
    total_scans: int
    total_complete: int
    total_breaking: int
    total_patches: int
    total_prs: int


# ── Routes ─────────────────────────────────────────────────────────

@router.get("/health")
def health_check():
    return {"status": "ok", "app": "APIDoctor v1.0"}


@router.get("/stats", response_model=DashboardStatsResponse)
def dashboard_stats(db: Session = Depends(get_db)):
    """Aggregate dashboard statistics."""
    scans = db.query(Scan).all()
    return DashboardStatsResponse(
        total_scans=len(scans),
        total_complete=sum(1 for s in scans if s.status == "complete"),
        total_breaking=sum(s.total_breaking for s in scans),
        total_patches=sum(s.total_patches for s in scans),
        total_prs=db.query(PullRequest).count(),
    )


@router.post("/scans", response_model=ScanResponse)
def create_scan(req: ScanCreateRequest, db: Session = Depends(get_db)):
    """Create a new scan and start the pipeline in the background."""
    repo_url_str = req.repo_url.strip().rstrip("/")
    parts = repo_url_str.split("/")
    repo_name = f"{parts[-2]}/{parts[-1]}" if len(parts) >= 2 else repo_url_str

    scan = Scan(
        repo_url=repo_url_str,
        repo_name=repo_name,
        status="pending",
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    # Launch pipeline in a background thread
    scan_id = scan.id

    def _run_pipeline():
        bg_db = SessionLocal()
        try:
            orchestrator = PipelineOrchestrator(bg_db, scan_id)
            orchestrator.run()
        except Exception as exc:
            logger.exception("Background pipeline failed: %s", exc)
        finally:
            bg_db.close()

    thread = threading.Thread(target=_run_pipeline, daemon=True)
    thread.start()

    return _scan_to_response(scan)


@router.get("/scans", response_model=List[ScanResponse])
def list_scans(db: Session = Depends(get_db)):
    """List all scans, newest first."""
    scans = db.query(Scan).order_by(Scan.created_at.desc()).all()
    return [_scan_to_response(s) for s in scans]


@router.get("/scans/{scan_id}", response_model=ScanResponse)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    """Get scan summary."""
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return _scan_to_response(scan)


@router.get("/scans/{scan_id}/detail")
def get_scan_detail(scan_id: str, db: Session = Depends(get_db)):
    """Get full scan detail: dependencies, breaking changes, locations, patches."""
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    deps = db.query(Dependency).filter(Dependency.scan_id == scan_id).all()

    # Build nested structure: breaking change → affected locations → patches
    breaking_changes_nested = []
    for dep in deps:
        bcs = db.query(BreakingChange).filter(BreakingChange.dependency_id == dep.id).all()
        for bc in bcs:
            locations = db.query(AffectedLocation).filter(
                AffectedLocation.breaking_change_id == bc.id
            ).all()

            loc_list = []
            for loc in locations:
                patches = db.query(Patch).filter(Patch.location_id == loc.id).all()
                loc_list.append({
                    "id": loc.id,
                    "file_path": loc.file_path,
                    "line_number": loc.line_number,
                    "code_snippet": loc.code_snippet,
                    "context_before": loc.context_before,
                    "context_after": loc.context_after,
                    "enclosing_function": loc.enclosing_function,
                    "detection_confidence": loc.detection_confidence,
                    "detection_method": loc.detection_method,
                    "patches": [
                        {
                            "id": p.id,
                            "original_code": p.original_code,
                            "patched_code": p.patched_code,
                            "explanation": p.explanation,
                            "confidence_score": p.confidence_score,
                            "syntax_valid": p.syntax_valid,
                            "status": p.status,
                        }
                        for p in patches
                    ],
                })

            breaking_changes_nested.append({
                "id": bc.id,
                "dependency_name": dep.name,
                "dependency_pinned": dep.pinned_version,
                "dependency_latest": dep.latest_version,
                "change_type": bc.change_type,
                "description": bc.description,
                "old_api": bc.old_api,
                "new_api": bc.new_api,
                "old_version": bc.old_version,
                "new_version": bc.new_version,
                "severity": bc.severity,
                "affected_locations": loc_list,
            })

    logs = db.query(PipelineLog).filter(
        PipelineLog.scan_id == scan_id
    ).order_by(PipelineLog.timestamp).all()

    return {
        "scan": _scan_to_response(scan),
        "dependencies": [
            {
                "id": d.id,
                "name": d.name,
                "pinned_version": d.pinned_version,
                "latest_version": d.latest_version,
                "has_update": d.has_update,
                "has_breaking_change": d.has_breaking_change,
                "source_file": d.source_file,
            }
            for d in deps
        ],
        "breaking_changes": breaking_changes_nested,
        "logs": [
            {
                "id": log.id,
                "stage": log.stage,
                "level": log.level,
                "message": log.message,
                "timestamp": str(log.timestamp),
            }
            for log in logs
        ],
    }


@router.get("/scans/{scan_id}/logs", response_model=List[LogResponse])
def get_scan_logs(scan_id: str, db: Session = Depends(get_db)):
    """Get pipeline logs for a scan (for live polling)."""
    logs = db.query(PipelineLog).filter(
        PipelineLog.scan_id == scan_id
    ).order_by(PipelineLog.timestamp).all()

    return [
        LogResponse(
            id=log.id,
            stage=log.stage,
            level=log.level,
            message=log.message,
            timestamp=str(log.timestamp),
        )
        for log in logs
    ]


@router.websocket("/ws/scans/{scan_id}")
async def websocket_scan_logs(websocket: WebSocket, scan_id: str):
    """Stream pipeline logs over WebSocket in real-time."""
    await websocket.accept()
    last_sent_id = 0
    try:
        while True:
            db = SessionLocal()
            try:
                logs = db.query(PipelineLog).filter(
                    PipelineLog.scan_id == scan_id,
                    PipelineLog.id > last_sent_id
                ).order_by(PipelineLog.timestamp).all()

                for log in logs:
                    last_sent_id = log.id
                    await websocket.send_json({
                        "id": log.id,
                        "stage": log.stage,
                        "level": log.level,
                        "message": log.message,
                        "timestamp": str(log.timestamp),
                    })

                scan = db.query(Scan).filter(Scan.id == scan_id).first()
                if scan and scan.status in ("complete", "error"):
                    await websocket.send_json({"event": "finished", "status": scan.status})
                    break
            finally:
                db.close()
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for scan %s", scan_id)
    except Exception as exc:
        logger.warning("WebSocket error for scan %s: %s", scan_id, exc)



@router.post("/scans/{scan_id}/create-pr", response_model=PullRequestResponse)
def create_pr_endpoint(scan_id: str, db: Session = Depends(get_db)):
    """Trigger GitHub PR creation for valid scan patches."""
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    automator = PRAutomator()
    try:
        pr_record = automator.create_pull_request(db, scan_id)
        return PullRequestResponse(
            id=pr_record.id,
            scan_id=pr_record.scan_id,
            pr_number=pr_record.pr_number,
            pr_url=pr_record.pr_url,
            branch_name=pr_record.branch_name,
            title=pr_record.title,
            status=pr_record.status,
        )
    except Exception as exc:
        logger.exception("Failed to create PR for scan %s", scan_id)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/evaluation")
def get_evaluation_metrics():
    """Run benchmark evaluation and return summary metrics."""
    try:
        engine = EvaluationEngine()
        metrics = engine.run_benchmark()
        return metrics
    except Exception as exc:
        logger.exception("Failed to run evaluation benchmark")
        raise HTTPException(status_code=500, detail=str(exc))


# ── Helpers ────────────────────────────────────────────────────────

def _scan_to_response(scan: Scan) -> ScanResponse:
    return ScanResponse(
        id=scan.id,
        repo_url=scan.repo_url,
        repo_name=scan.repo_name,
        status=scan.status,
        current_stage=scan.current_stage,
        total_deps=scan.total_deps or 0,
        total_breaking=scan.total_breaking or 0,
        total_locations=scan.total_locations or 0,
        total_patches=scan.total_patches or 0,
        total_valid_patches=scan.total_valid_patches or 0,
        error_message=scan.error_message,
        duration_seconds=scan.duration_seconds,
    )
