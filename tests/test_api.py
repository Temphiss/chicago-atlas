from fastapi.testclient import TestClient
from src.app import app


def test_health_and_locations():
    with TestClient(app) as c:
        assert c.get("/health").json()["status"] == "ok"
        r = c.get("/locations")
        assert r.status_code == 200
        assert len(r.json()) > 0
