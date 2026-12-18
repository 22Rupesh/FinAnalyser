from fastapi.testclient import TestClient

from app.chain import AnalysisPipeline
from app.main import app
from app.models import AnalysisResponse
from app.routers import analysis

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "FinAnalyser API", "version": "1.0.0"}


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_rejects_non_pdf_upload():
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("report.txt", b"not a pdf", "text/plain")},
    )

    assert response.status_code == 400
    assert "Only PDF" in response.json()["detail"]


def test_rejects_oversized_upload(monkeypatch):
    monkeypatch.setattr(analysis, "MAX_FILE_SIZE", 8)

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("report.pdf", b"%PDF-1.4 longer than limit", "application/pdf")},
    )

    assert response.status_code == 413
    assert "File too large" in response.json()["detail"]


def test_successful_upload_returns_pipeline_result(monkeypatch):
    async def fake_process(self, file_bytes):
        assert file_bytes == b"%PDF-1.4 test"
        return AnalysisResponse(task_id="task-123", status="completed")

    monkeypatch.setattr(AnalysisPipeline, "process", fake_process)

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("report.pdf", b"%PDF-1.4 test", "application/pdf")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "task-123"
    assert body["status"] == "completed"
