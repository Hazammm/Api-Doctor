import pytest
from unittest.mock import patch
from backend.models.scan import Scan
from backend.models.dependency import Dependency
from backend.modules.pipeline import PipelineOrchestrator

def test_pipeline_orchestrator(db_session, sample_repo_dir):
    # Create scan record
    scan = Scan(repo_url="https://github.com/test/repo", repo_name="test/repo", status="pending")
    db_session.add(scan)
    db_session.commit()
    db_session.refresh(scan)

    orchestrator = PipelineOrchestrator(db_session, scan.id)

    mock_enriched = [
        {
            "name": "pandas",
            "pinned_version": "1.5.3",
            "latest_version": "2.0.0",
            "has_update": True,
            "has_breaking_change": True,
            "breaking_changes": [{
                "old_api": "df.append(other)",
                "description": "DataFrame.append removed",
                "old_version": "1.5.3",
                "new_version": "2.0.0",
                "severity": "breaking",
            }]
        }
    ]

    with patch.object(orchestrator, "_clone_repo", return_value=sample_repo_dir), \
         patch("backend.modules.pipeline.ChangelogMonitor.check_all", return_value=mock_enriched):
        orchestrator.run()

    # Verify scan completed
    updated_scan = db_session.query(Scan).filter(Scan.id == scan.id).first()
    assert updated_scan.status == "complete"
    assert updated_scan.total_deps > 0
    assert len(updated_scan.pipeline_logs) > 0
