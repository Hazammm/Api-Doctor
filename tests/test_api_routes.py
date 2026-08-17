import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.database
from backend.database import Base, get_db
from backend.main import app

test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with patch("backend.database.engine", test_engine), \
         patch("backend.database.SessionLocal", TestingSessionLocal), \
         patch("backend.api.routes.SessionLocal", TestingSessionLocal):
        yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)

def test_health_check():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_dashboard_stats():
    client = TestClient(app)
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_scans" in data

def test_create_and_get_scan():
    client = TestClient(app)
    with patch("backend.api.routes.PipelineOrchestrator.run"):
        response = client.post("/api/scans", json={"repo_url": "https://github.com/psf/requests"})
        assert response.status_code == 200
        data = response.json()
        assert data["repo_name"] == "psf/requests"
        scan_id = data["id"]

        # Fetch scan summary
        get_res = client.get(f"/api/scans/{scan_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == scan_id

        # Fetch scan details
        detail_res = client.get(f"/api/scans/{scan_id}/detail")
        assert detail_res.status_code == 200
        assert "dependencies" in detail_res.json()
