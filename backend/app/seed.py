import os
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.config import SEED_DEMO_ON_START
from app.models import CreditApplication, CreditModelVersion, User
from app.scoring import DATASET_SIZE, MODEL_ALGORITHM, MODEL_AUC, MODEL_ID, score_and_explain

DEMO_USERS = [
    (
        "usr-underwriter",
        "underwriter@creditlens.local",
        "Elena Vance (Underwriter)",
        "UNDERWRITER",
        os.getenv("DEMO_UNDERWRITER_PASSWORD", "Underwriter123!"),
    ),
    (
        "usr-analyst",
        "analyst@creditlens.local",
        "Marcus Chen (Analyst)",
        "ANALYST",
        os.getenv("DEMO_ANALYST_PASSWORD", "Analyst123!"),
    ),
    (
        "usr-admin",
        "admin@creditlens.local",
        "Priya Nair (Admin)",
        "ADMIN",
        os.getenv("DEMO_ADMIN_PASSWORD", "Admin123!"),
    ),
]

DEMO_APPLICATIONS = [
    {
        "id": "app-1001",
        "applicant_name": "Nadia Okafor",
        "applicant_group": "GROUP_A",
        "annual_income": 92000.0,
        "debt_to_income": 0.21,
        "credit_history_months": 78,
        "missed_payments": 0,
        "utilization_pct": 22.0,
        "loan_amount": 18000.0,
    },
    {
        "id": "app-1002",
        "applicant_name": "Devansh Kulkarni",
        "applicant_group": "GROUP_B",
        "annual_income": 44000.0,
        "debt_to_income": 0.49,
        "credit_history_months": 24,
        "missed_payments": 2,
        "utilization_pct": 74.0,
        "loan_amount": 26000.0,
    },
]


def ensure_active_model(db: Session) -> None:
    stmt = (
        pg_insert(CreditModelVersion)
        .values(
            id=MODEL_ID,
            algorithm=MODEL_ALGORITHM,
            auc_score=MODEL_AUC,
            dataset_size=DATASET_SIZE,
            status="ACTIVE",
        )
        .on_conflict_do_nothing(index_elements=["id"])
    )
    db.execute(stmt)
    db.commit()


def seed_if_empty(db: Session, include_demo: bool | None = None) -> None:
    ensure_active_model(db)
    should_seed_demo = SEED_DEMO_ON_START if include_demo is None else include_demo
    if not should_seed_demo:
        return

    for uid, email, full_name, role, raw_pw in DEMO_USERS:
        salt, pw_hash = hash_password(raw_pw)
        stmt = (
            pg_insert(User)
            .values(
                id=uid,
                email=email,
                full_name=full_name,
                role=role,
                password_salt=salt,
                password_hash=pw_hash,
                is_active=True,
            )
            .on_conflict_do_nothing(index_elements=["email"])
        )
        db.execute(stmt)

    if db.query(CreditApplication).count() == 0:
        for sample in DEMO_APPLICATIONS:
            scored = score_and_explain(sample)
            stmt = (
                pg_insert(CreditApplication)
                .values(
                    **sample,
                    default_probability=scored["default_probability"],
                    risk_band=scored["risk_band"],
                    explanations_json=scored["explanations"],
                    decision=scored["decision"],
                    model_version_id=MODEL_ID,
                    created_by="system@creditlens.local",
                )
                .on_conflict_do_nothing(index_elements=["id"])
            )
            db.execute(stmt)
    db.commit()
