from fastapi.testclient import TestClient
from app.main import app, seed_if_empty
from app.models import SessionLocal

with SessionLocal() as db:
    seed_if_empty(db)

client = TestClient(app)


def test_explainable_scoring_validation_and_human_override():
    assert client.get("/api/v1/health").status_code == 200

    # Invalid feature validation
    bad = client.post("/api/v1/applications", json={
        "applicant_name": "Invalid",
        "annual_income": -100,
        "debt_to_income": 0.3,
        "credit_history_months": 12,
        "missed_payments": 0,
        "utilization_pct": 20,
        "loan_amount": 5000,
    })
    assert bad.status_code == 422

    # Valid high-risk applicant
    res = client.post("/api/v1/applications", json={
        "applicant_name": "Test Applicant",
        "applicant_group": "GROUP_B",
        "annual_income": 32000,
        "debt_to_income": 0.62,
        "credit_history_months": 14,
        "missed_payments": 3,
        "utilization_pct": 85,
        "loan_amount": 28000,
    })
    assert res.status_code == 201
    body = res.json()
    assert body["risk_band"] in ("HIGH", "VERY_HIGH")
    assert len(body["explanations"]) == 6

    # Human override requires rationale
    ovr = client.post(f"/api/v1/applications/{body['id']}/override", json={
        "decision": "APPROVED",
        "rationale": "Verified collateral & co-signer documentation",
    })
    assert ovr.status_code == 200
    assert ovr.json()["decision"] == "APPROVED"

    fairness = client.get("/api/v1/fairness")
    assert fairness.status_code == 200
    assert len(fairness.json()) >= 2
