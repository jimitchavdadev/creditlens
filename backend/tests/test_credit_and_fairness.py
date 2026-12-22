from tests.conftest import login_headers


def test_input_validation_rejects_bad_payloads(client):
    headers = login_headers(client, "analyst@creditlens.local", "Analyst123!")

    # Negative income
    r1 = client.post("/api/v1/applications", headers=headers, json={
        "applicant_name": "Invalid",
        "applicant_group": "GROUP_A",
        "annual_income": -100,
        "debt_to_income": 0.3,
        "credit_history_months": 12,
        "missed_payments": 0,
        "utilization_pct": 20,
        "loan_amount": 5000,
    })
    assert r1.status_code == 422

    # Whitespace name & invalid cohort
    r2 = client.post("/api/v1/applications", headers=headers, json={
        "applicant_name": "   ",
        "applicant_group": "ROGUE_GROUP",
        "annual_income": 65000,
        "debt_to_income": 0.3,
        "credit_history_months": 24,
        "missed_payments": 0,
        "utilization_pct": 25,
        "loan_amount": 10000,
    })
    assert r2.status_code == 422

    # Raw Infinity float rejected
    r3 = client.post(
        "/api/v1/applications",
        headers={**headers, "Content-Type": "application/json"},
        content='{"applicant_name":"Inf","applicant_group":"GROUP_A","annual_income":Infinity,"debt_to_income":0.2,"credit_history_months":24,"missed_payments":0,"utilization_pct":20,"loan_amount":5000}',
    )
    assert r3.status_code == 422


def test_scoring_models_override_audit_log_and_fairness(client):
    analyst_h = login_headers(client, "analyst@creditlens.local", "Analyst123!")
    uw_h = login_headers(client, "underwriter@creditlens.local", "Underwriter123!")

    models = client.get("/api/v1/models", headers=analyst_h)
    assert models.status_code == 200
    assert len(models.json()) >= 1
    active_model = models.json()[0]
    assert 0.5 < active_model["auc_score"] < 1.0
    assert active_model["dataset_size"] >= 500

    # High-risk applicant in GROUP_B
    res = client.post("/api/v1/applications", headers=headers_or(analyst_h), json={
        "applicant_name": "Test High Risk",
        "applicant_group": "GROUP_B",
        "annual_income": 28000,
        "debt_to_income": 0.85,
        "credit_history_months": 8,
        "missed_payments": 5,
        "utilization_pct": 92,
        "loan_amount": 45000,
    })
    assert res.status_code == 201
    app_data = res.json()
    assert app_data["risk_band"] in ("HIGH", "VERY_HIGH")
    assert app_data["model_version_id"] == active_model["id"]
    assert len(app_data["explanations"]) == 6

    # Short rationale rejected
    bad_ovr = client.post(
        f"/api/v1/applications/{app_data['id']}/override",
        headers=uw_h,
        json={"decision": "APPROVED", "rationale": "ok"},
    )
    assert bad_ovr.status_code == 422

    # Valid override derives actor from JWT
    ovr = client.post(
        f"/api/v1/applications/{app_data['id']}/override",
        headers=uw_h,
        json={"decision": "APPROVED", "rationale": "Verified collateral & co-signer documentation"},
    )
    assert ovr.status_code == 200
    assert ovr.json()["application"]["decision"] == "APPROVED"
    assert ovr.json()["log"]["actor"] == "underwriter@creditlens.local"

    # Duplicate no-op override returns 409
    dup = client.post(
        f"/api/v1/applications/{app_data['id']}/override",
        headers=uw_h,
        json={"decision": "APPROVED", "rationale": "Duplicate check"},
    )
    assert dup.status_code == 409

    # Audit log readable
    logs = client.get(f"/api/v1/applications/{app_data['id']}/logs", headers=analyst_h)
    assert logs.status_code == 200
    assert len(logs.json()) == 1
    assert logs.json()[0]["actor"] == "underwriter@creditlens.local"

    # Pagination & Fairness
    apps_page = client.get("/api/v1/applications?limit=2&offset=0", headers=analyst_h)
    assert apps_page.status_code == 200
    assert len(apps_page.json()["items"]) == 2
    assert apps_page.json()["total"] >= 3

    fairness = client.get("/api/v1/fairness", headers=analyst_h)
    assert fairness.status_code == 200
    assert len(fairness.json()["cohorts"]) >= 2
    assert fairness.json()["disparate_impact_ratio"] is not None


def headers_or(h):
    return h
