import pytest
from unittest.mock import patch, MagicMock
from backend.models.scan import Scan
from backend.models.patch import Patch
from backend.models.affected_location import AffectedLocation
from backend.modules.pr_automator import PRAutomator

def test_parse_repo_name():
    assert PRAutomator.parse_repo_name("https://github.com/psf/requests") == "psf/requests"
    assert PRAutomator.parse_repo_name("https://github.com/pandas-dev/pandas.git") == "pandas-dev/pandas"
    assert PRAutomator.parse_repo_name("https://github.com/pallets/flask/") == "pallets/flask"

def test_build_pr_body():
    patches = [{
        "file_path": "main.py",
        "line_number": 10,
        "original_code": "df.append(rec)",
        "patched_code": "pd.concat([df, rec])",
        "explanation": "Replaced .append with pd.concat",
        "confidence_score": 0.95
    }]
    body = PRAutomator.build_pr_body("test/repo", patches)
    assert "APIDoctor Automated Dependency Fix" in body
    assert "main.py" in body
    assert "pd.concat" in body
    assert "95%" in body

def test_create_pull_request_simulated(db_session):
    scan = Scan(repo_url="https://github.com/test/repo", repo_name="test/repo", status="complete")
    db_session.add(scan)
    db_session.commit()
    db_session.refresh(scan)

    loc = AffectedLocation(breaking_change_id="bc1", file_path="main.py", line_number=5, code_snippet="df.append(r)")
    db_session.add(loc)
    db_session.commit()
    db_session.refresh(loc)

    patch_rec = Patch(location_id=loc.id, original_code="df.append(r)", patched_code="pd.concat([df, r])", status="validated", confidence_score=0.95)
    db_session.add(patch_rec)
    db_session.commit()

    automator = PRAutomator() # no token -> dry-run simulated mode
    pr = automator.create_pull_request(db_session, scan.id)

    assert pr.scan_id == scan.id
    assert pr.pr_number == 1
    assert "apidoctor/fix-" in pr.branch_name
    assert pr.status in ("simulated", "open")

def test_create_pull_request_pygithub_mock(db_session):
    scan = Scan(repo_url="https://github.com/test/repo", repo_name="test/repo", status="complete")
    db_session.add(scan)
    db_session.commit()
    db_session.refresh(scan)

    mock_gh = MagicMock()
    mock_repo = MagicMock()
    mock_branch = MagicMock()
    mock_branch.commit.sha = "1234567890abcdef"
    mock_repo.get_branch.return_value = mock_branch
    mock_repo.default_branch = "main"
    
    mock_pr = MagicMock()
    mock_pr.number = 42
    mock_pr.html_url = "https://github.com/test/repo/pull/42"
    mock_repo.create_pull.return_value = mock_pr

    mock_gh.get_repo.return_value = mock_repo

    automator = PRAutomator()
    automator.gh = mock_gh

    pr = automator.create_pull_request(db_session, scan.id)
    assert pr.pr_number == 42
    assert pr.pr_url == "https://github.com/test/repo/pull/42"
