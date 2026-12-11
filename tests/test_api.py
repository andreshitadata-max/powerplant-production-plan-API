import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
EXAMPLES = Path("example_payloads")

# helper function to load JSON files from the example_payloads directory
def load(name: str):
    return json.loads((EXAMPLES / name).read_text())

# Test valid payload
def test_matches_expected_response():
    response = client.post("/productionplan", json=load("payload3.json"))
    assert response.status_code == 200
    assert response.json() == load("response3.json")

# Test impossible load
def test_impossible_load_returns_422():
    payload = load("payload3.json") | {"load": 100000}
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 422

# Test invalid payload
def test_invalid_payload_returns_422():
    response = client.post("/productionplan", json={"load": -1})
    assert response.status_code == 422