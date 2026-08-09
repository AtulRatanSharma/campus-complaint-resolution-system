import os
os.environ["USE_MOCK_DB"] = "true"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_complaint():
    payload = {
        "title": "Broken classroom fan",
        "description": "The fan in classroom 204 is not working during lectures.",
        "category": "Classroom",
        "priority": "Medium",
        "reported_by": "Test Student",
        "reporter_email": "test@example.com",
    }
    created = client.post("/api/complaints", json=payload)
    assert created.status_code == 201
    complaint_id = created.json()["id"]

    fetched = client.get(f"/api/complaints/{complaint_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == payload["title"]
