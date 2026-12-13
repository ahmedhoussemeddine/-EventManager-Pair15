import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, build_database_url, create_db_engine, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_and_fetch_event_integration(client):
    response = client.post(
        "/events/",
        json={
            "title": "DevOps Integration Conf",
            "location": "Constantine",
            "date": "2030-12-01",
            "capacity": 200,
        },
    )
    assert response.status_code == 201
    event_id = response.json()["id"]

    get_resp = client.get(f"/events/{event_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "DevOps Integration Conf"

    filtered = client.get("/events/", params={"title": "devops", "location": "constantine"})
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1


def test_register_participant_to_event_integration(client):
    e_resp = client.post(
        "/events/",
        json={
            "title": "Cybersecurity Workshop",
            "location": "NTIC",
            "date": "2030-11-15",
            "capacity": 50,
        },
    )
    assert e_resp.status_code == 201
    event_id = e_resp.json()["id"]

    p_resp = client.post(
        "/participants/",
        json={"name": "Alice Dev", "email": "alice@example.com"},
    )
    assert p_resp.status_code == 201
    part_id = p_resp.json()["id"]

    reg_resp = client.post(f"/events/{event_id}/register/{part_id}")
    assert reg_resp.status_code == 201

    list_resp = client.get(f"/events/{event_id}/participants")
    assert list_resp.status_code == 200
    assert any(p["id"] == part_id for p in list_resp.json())


def test_register_non_existent_event_returns_404(client):
    response = client.post("/events/9999/register/1")
    assert response.status_code == 404


def test_metrics_and_health_endpoints(client):
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert "Welcome" in root_resp.json()["message"]

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json() == {"status": "ok"}

    client.get("/events/")
    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    assert "http_requests_total" in metrics_resp.text


def test_inject_error_returns_500(client):
    resp = client.get("/events/", params={"inject_error": "true"})
    assert resp.status_code == 500


def test_database_url_resolution(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.delenv("SQLITE_DATA_DIR", raising=False)
    assert build_database_url() == "sqlite:///./events.db"

    monkeypatch.setenv("SQLITE_DATA_DIR", str(tmp_path))
    assert str(tmp_path) in build_database_url()

    monkeypatch.setenv("POSTGRES_HOST", "postgres-service")
    monkeypatch.setenv("POSTGRES_USER", "myuser")
    monkeypatch.setenv("POSTGRES_PASSWORD", "mypass")
    monkeypatch.setenv("POSTGRES_DB", "mydb")
    pg_url = build_database_url()
    assert pg_url == "postgresql://myuser:mypass@postgres-service:5432/mydb"

    monkeypatch.setenv("DATABASE_URL", "sqlite:///./custom.db")
    assert build_database_url() == "sqlite:///./custom.db"
    custom_engine = create_db_engine("sqlite://")
    custom_engine.dispose()
