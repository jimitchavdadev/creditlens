import json
import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_db, require_roles
from app.models import CreditApplication, CreditDecisionLog, CreditModelVersion, User
from app.schemas import ApplicationIntake, OverrideRequest
from app.scoring import score_and_explain, validate_features

logger = logging.getLogger("creditlens.credit")
credit_router = APIRouter(prefix="/api/v1")


def _serialize_app(a: CreditApplication) -> dict:
    explanations = a.explanations_json
    if isinstance(explanations, str):
        explanations = json.loads(explanations)
    return {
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
        "explanations": explanations,
        "decision": a.decision,
        "model_version_id": a.model_version_id,
        "created_by": a.created_by,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    }


@credit_router.get("/applications")
def list_applications(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total = db.query(func.count(CreditApplication.id)).scalar() or 0
    apps = (
        db.query(CreditApplication)
        .order_by(CreditApplication.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {"items": [_serialize_app(a) for a in apps], "total": total, "limit": limit, "offset": offset}


@credit_router.post("/applications", status_code=status.HTTP_201_CREATED)
def assess_application(
    req: ApplicationIntake,
    user: User = Depends(require_roles("ANALYST", "UNDERWRITER", "ADMIN")),
    db: Session = Depends(get_db),
):
    payload = req.model_dump()
    errors = validate_features(payload)
    if errors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="; ".join(errors))

    active_model = (
        db.query(CreditModelVersion)
        .filter(CreditModelVersion.status == "ACTIVE")
        .order_by(CreditModelVersion.trained_at.desc())
        .first()
    )
    if not active_model:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No active scoring model")

    res = score_and_explain(payload)
    rec = CreditApplication(
        id=f"app-{uuid.uuid4().hex[:8]}",
        **payload,
        default_probability=res["default_probability"],
        risk_band=res["risk_band"],
        explanations_json=res["explanations"],
        decision=res["decision"],
        model_version_id=active_model.id,
        created_by=user.email,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    logger.info("Assessed application id=%s band=%s actor=%s", rec.id, rec.risk_band, user.email)
    return _serialize_app(rec)


@credit_router.post("/applications/{app_id}/override")
def override_decision(
    app_id: str,
    req: OverrideRequest,
    user: User = Depends(require_roles("UNDERWRITER", "ADMIN")),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(CreditApplication)
        .filter(CreditApplication.id == app_id)
        .with_for_update()
        .first()
    )
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    if rec.decision == req.decision:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Application is already {req.decision}")

    prev = rec.decision
    rec.decision = req.decision
    log_entry = CreditDecisionLog(
        id=f"dec-{uuid.uuid4().hex[:8]}",
        application_id=rec.id,
        previous_decision=prev,
        new_decision=req.decision,
        actor=user.email,
        rationale=req.rationale,
    )
    db.add(log_entry)
    db.commit()
    db.refresh(rec)
    logger.info("Override app=%s %s->%s actor=%s", rec.id, prev, req.decision, user.email)
    return {
        "application": _serialize_app(rec),
        "log": {
            "id": log_entry.id,
            "application_id": log_entry.application_id,
            "previous_decision": prev,
            "new_decision": req.decision,
            "actor": user.email,
            "rationale": log_entry.rationale,
            "created_at": log_entry.created_at.isoformat() if log_entry.created_at else None,
        },
    }


@credit_router.get("/applications/{app_id}/logs")
def get_application_logs(
    app_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exists = db.query(CreditApplication.id).filter(CreditApplication.id == app_id).first()
    if not exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    logs = (
        db.query(CreditDecisionLog)
        .filter(CreditDecisionLog.application_id == app_id)
        .order_by(CreditDecisionLog.created_at.desc())
        .all()
    )
    return [
        {
            "id": log.id,
            "application_id": log.application_id,
            "previous_decision": log.previous_decision,
            "new_decision": log.new_decision,
            "actor": log.actor,
            "rationale": log.rationale,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]
