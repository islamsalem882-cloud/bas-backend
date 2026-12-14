from fastapi.testclient import TestClient

from bas_backend.main import create_app

client = TestClient(create_app(), raise_server_exceptions=False)


def test_health_ok():
    r = client.get("/api/v1/health/")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_version_has_version():
    r = client.get("/api/v1/version/")
    assert r.status_code == 200
    assert "version" in r.json()


def test_ready_unavailable(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://postgres:devpass@127.0.0.1:59999/bas"
    )
    r = client.get("/api/v1/ready/")
    assert r.status_code == 503
    assert r.headers["content-type"].startswith("application/problem+json")
    assert r.json()["code"] == "dependency_unavailable"


def test_not_found_is_problem_json():
    r = client.get("/nope")
    assert r.status_code == 404
    assert r.json()["code"] == "http_error"


def test_unhandled_error_hides_details():
    app = create_app()

    @app.get("/boom")
    def boom():
        raise RuntimeError("secret detail")

    c = TestClient(app, raise_server_exceptions=False)
    r = c.get("/boom")
    assert r.status_code == 500
    assert "secret detail" not in r.text
    assert r.json()["code"] == "internal_error"