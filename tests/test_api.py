import pytest
from fastapi.testclient import TestClient

from app import main
from app.store import MissionStore


@pytest.fixture(autouse=True)
def fresh_store(monkeypatch):
    monkeypatch.setattr(main, "store", MissionStore())


client = TestClient(main.app)


def test_generate_mission_success():
    response = client.post("/generate-mission", json={"mission_type": "rescue", "difficulty": 2})
    assert response.status_code == 200
    data = response.json()
    assert data["mission_type"] == "rescue"
    assert "level 2 challenges" in data["description"]


def test_invalid_inputs_return_400():
    response = client.post("/generate-mission", json={"mission_type": "unknown", "difficulty": 5})
    assert response.status_code == 400
    assert "Invalid" in response.json()["detail"]


def test_empty_fields_return_400_both_required():
    response = client.post("/generate-mission", json={"mission_type": "", "difficulty": ""})
    assert response.status_code == 400
    assert "required" in response.json()["detail"]


def test_non_json_body_returns_400():
    response = client.post(
        "/generate-mission",
        content="this is not json",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 400


def test_last_missions_empty_at_start():
    assert client.get("/last-missions").json() == []


def test_last_missions_keeps_only_last_five():
    descriptions = []
    for _ in range(7):
        r = client.post("/generate-mission", json={"mission_type": "exploration", "difficulty": 3})
        descriptions.append(r.json()["description"])
    result = client.get("/last-missions").json()
    assert len(result) == 5
    assert result == descriptions[-5:]


def test_mission_types_endpoint():
    data = client.get("/mission-types").json()
    assert "exploration" in data["mission_types"]
    
def test_briefing_is_null_when_llm_unavailable(monkeypatch):
    monkeypatch.setattr(main, "generate_briefing", lambda *a: None)
    data = client.post("/generate-mission", json={"mission_type": "rescue", "difficulty": 2}).json()
    assert data["briefing"] is None
    assert "level 2 challenges" in data["description"]


def test_briefing_included_when_llm_works(monkeypatch):
    monkeypatch.setattr(main, "generate_briefing", lambda *a: "Stay sharp, pilot.")
    data = client.post("/generate-mission", json={"mission_type": "rescue", "difficulty": 2}).json()
    assert data["briefing"] == "Stay sharp, pilot."