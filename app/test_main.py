import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_carestack.db"

from main import Base, app, engine  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readyz(client):
    response = client.get("/readyz")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_create_and_get_intake(client):
    payload = {
        "patient_alias": "demo-patient-01",
        "pain_region": "back",
        "severity": "moderate",
        "notes": "Synthetic lower-back stiffness after desk work",
    }
    created = client.post("/api/v1/intake", json=payload)
    assert created.status_code == 201
    data = created.json()
    assert data["patient_alias"] == "demo-patient-01"
    assert data["status"] == "received"

    fetched = client.get(f"/api/v1/intake/{data['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == data["id"]


def test_get_missing_intake_returns_404(client):
    response = client.get("/api/v1/intake/does-not-exist")
    assert response.status_code == 404


def test_metrics_endpoint_exposes_carestack_metrics(client):
    client.get("/healthz")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "carestack_http_requests_total" in response.text
