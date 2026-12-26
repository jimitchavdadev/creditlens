import pytest
from fastapi.testclient import TestClient

from app.auth import login_rate_limiter
from app.main import app
from app.models import Base, SessionLocal, engine
from app.seed import seed_if_empty


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db, include_demo=True)
    with TestClient(app) as tc:
        yield tc


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    login_rate_limiter.reset()
    yield


def login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
