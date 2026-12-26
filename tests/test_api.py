"""Tests for the FastAPI application."""

import pytest
from fastapi.testclient import TestClient

from resumeiq.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint():
    response = client.post("/analyze", json={
        "resume_text": "Skills: Python, Docker. Experience: built APIs. "
                       "Projects: chatbot. Education: B.Tech.",
        "job_description": "Python developer with Docker and AWS.",
    })
    assert response.status_code == 200
    data = response.json()
    assert 0 <= data["overall_score"] <= 100
    assert "Python" in data["matched_skills"]
    assert "AWS" in data["missing_skills"]


def test_analyze_rejects_empty_payload():
    response = client.post("/analyze", json={
        "resume_text": "", "job_description": ""})
    assert response.status_code == 422


def test_skills_endpoint():
    response = client.get("/skills")
    assert response.status_code == 200
    assert response.json()["total_skills"] >= 100


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
