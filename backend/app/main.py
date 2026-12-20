import json
import uuid
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import Base, CreditApplication, CreditDecisionLog, CreditModelVersion, SessionLocal, engine
from app.scoring import score_and_explain, validate_features

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CreditLens Explainable Credit API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_if_empty(db: Session) -> None:
    if db.query(CreditModelVersion).count() == 0:
        db.add(CreditModelVersion(id="clf-logreg-v1", algorithm="LogisticRegression + LinearSHAP", auc_score=0.94, status="ACTIVE"))
        db.flush()
    if db.query(CreditApplication).count() == 0:
        samples = [
            {"id": "app-1001", "applicant_name": "Nadia Okafor", "applicant_group": "GROUP_A", "annual_income": 92000, "debt_to_income": 0.21, "credit_history_months": 78, "missed_payments": 0, "utilization_pct": 22, "loan_amount": 18000},
            {"id": "app-1002", "applicant_name": "Devansh Kulkarni", "applicant_group": "GROUP_B", "annual_income": 44000, "debt_to_income": 0.49, "credit_history_months": 24, "missed_payments": 2, "utilization_pct": 74, "loan_amount": 26000},
        ]
        for s in samples:
            res = score_and_explain(s)
            db.add(CreditApplication(
                **s,
                default_probability=res["default_probability"],
                risk_band=res["risk_band"],
                explanations_json=json.dumps(res["explanations"]),
                decision=res["decision"],
                model_version_id="clf-logreg-v1",
            ))
    db.commit()


@app.on_event("startup")
def on_startup():
    with SessionLocal() as db:
        seed_if_empty(db)


class ApplicationIntake(BaseModel):
    applicant_name: str
    applicant_group: str = "GROUP_A"
    annual_income: float
    debt_to_income: float
    credit_history_months: int
    missed_payments: int
    utilization_pct: float
    loan_amount: float


class OverrideRequest(BaseModel):
    decision: str  # APPROVED, DECLINED
    actor: str = "underwriter@creditlens.local"
    rationale: str


@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "creditlens-api"}


@app.get("/api/v1/models")
def list_models(db: Session = Depends(get_db)):
    return [{"id": m.id, "algorithm": m.algorithm, "auc_score": m.auc_score, "status": m.status, "trained_at": m.trained_at} for m in db.query(CreditModelVersion).all()]


@app.get("/api/v1/applications")
def list_applications(db: Session = Depends(get_db)):
    apps = db.query(CreditApplication).order_by(CreditApplication.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "applicant_name": a.applicant_name,
            "applicant_group": a.applicant_group,
            "annual_income": a.annual_income,
            "debt_to_income": a.debt_to_income,
            "credit_history_months": a.credit_history_months,
            "missed_payments": a.missed_payments,
            "utilization_pct": a.utilization_pct,
            "loan_amount": a.loan_amount,
            "default_probability": a.default_probability,
            "risk_band": a.risk_band,
            "explanations": json.loads(a.explanations_json),
            "decision": a.decision,
            "model_version_id": a.model_version_id,
        }
        for a in apps
    ]


@app.post("/api/v1/applications", status_code=201)
def assess_application(req: ApplicationIntake, db: Session = Depends(get_db)):
    payload = req.model_dump()
    errors = validate_features(payload)
    if errors:
        raise HTTPException(status_code=422, detail="; ".join(errors))
    res = score_and_explain(payload)
    app_id = f"app-{uuid.uuid4().hex[:8]}"
    rec = CreditApplication(
        id=app_id,
        **payload,
        default_probability=res["default_probability"],
        risk_band=res["risk_band"],
        explanations_json=json.dumps(res["explanations"]),
        decision=res["decision"],
        model_version_id="clf-logreg-v1",
    )
    db.add(rec)
    db.commit()
    return {"id": app_id, **payload, **res}


@app.post("/api/v1/applications/{app_id}/override")
def override_decision(app_id: str, req: OverrideRequest, db: Session = Depends(get_db)):
    if req.decision not in ("APPROVED", "DECLINED"):
        raise HTTPException(status_code=400, detail="Decision must be APPROVED or DECLINED")
    if not req.rationale.strip():
        raise HTTPException(status_code=400, detail="Rationale is required for human override")
    rec = db.query(CreditApplication).filter(CreditApplication.id == app_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Application not found")

    prev = rec.decision
    rec.decision = req.decision
    db.add(CreditDecisionLog(
        id=f"dec-{uuid.uuid4().hex[:8]}",
        application_id=rec.id,
        previous_decision=prev,
        new_decision=req.decision,
        actor=req.actor,
        rationale=req.rationale.strip(),
    ))
    db.commit()
    return {"id": rec.id, "previous_decision": prev, "decision": rec.decision}


@app.get("/api/v1/fairness")
def fairness_metrics(db: Session = Depends(get_db)):
    apps = db.query(CreditApplication).all()
    groups: dict[str, list[CreditApplication]] = {}
    for a in apps:
        groups.setdefault(a.applicant_group, []).append(a)
    summary = []
    for grp, items in sorted(groups.items()):
        approved = len([x for x in items if x.decision in ("APPROVED", "RECOMMENDED_APPROVE")])
        avg_prob = sum(x.default_probability for x in items) / len(items)
        summary.append({
            "group": grp,
            "count": len(items),
            "approval_rate_pct": round((approved / len(items)) * 100, 1),
            "mean_default_prob": round(avg_prob, 4),
        })
    return summary
