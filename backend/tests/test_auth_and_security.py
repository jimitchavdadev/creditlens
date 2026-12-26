from tests.conftest import login_headers


def test_health_ok(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"


def test_health_degraded_returns_503(client, monkeypatch):
    from app.routes_auth import get_db

    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise RuntimeError("DB down")

        def close(self):
            pass

    def _broken_db():
        yield BrokenSession()

    client.app.dependency_overrides[get_db] = _broken_db
    try:
        res = client.get("/api/v1/health")
        assert res.status_code == 503
        assert res.json()["status"] == "degraded"
    finally:
        client.app.dependency_overrides.pop(get_db, None)


def test_unauthenticated_access_blocked(client):
    assert client.get("/api/v1/applications").status_code == 401
    assert client.get("/api/v1/models").status_code == 401
    assert client.get("/api/v1/fairness").status_code == 401
    assert client.get("/api/v1/applications/app-1001/logs").status_code == 401
    assert client.post("/api/v1/applications", json={}).status_code == 401
    assert client.post("/api/v1/applications/app-1001/override", json={}).status_code == 401


def test_login_and_rbac_enforcement(client):
    bad = client.post("/api/v1/auth/login", json={"email": "analyst@creditlens.local", "password": "wrong"})
    assert bad.status_code == 401

    analyst_headers = login_headers(client, "analyst@creditlens.local", "Analyst123!")
    me = client.get("/api/v1/auth/me", headers=analyst_headers)
    assert me.status_code == 200
    assert me.json()["role"] == "ANALYST"

    # Analyst cannot override underwriting decisions
    forbidden = client.post(
        "/api/v1/applications/app-1001/override",
        headers=analyst_headers,
        json={"decision": "DECLINED", "rationale": "Analyst should be blocked"},
    )
    assert forbidden.status_code == 403


def test_login_rate_limiting(client):
    from app.auth import login_rate_limiter

    for _ in range(login_rate_limiter.max_requests):
        res = client.post("/api/v1/auth/login", json={"email": "nobody@creditlens.local", "password": "bad"})
        assert res.status_code == 401
    blocked = client.post("/api/v1/auth/login", json={"email": "nobody@creditlens.local", "password": "bad"})
    assert blocked.status_code == 429


def test_cors_rejects_evil_origin(client):
    res = client.options(
        "/api/v1/applications",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in res.headers
