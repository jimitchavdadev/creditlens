from fastapi import APIRouter, Depends
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_db
from app.models import CreditApplication, User

fairness_router = APIRouter(prefix="/api/v1")


@fairness_router.get("/fairness")
def fairness_metrics(_: User = Depends(get_current_user), db: Session = Depends(get_db)):
    approved_case = case(
        (CreditApplication.decision.in_(["APPROVED", "RECOMMENDED_APPROVE"]), 1),
        else_=0,
    )
    decided_case = case((CreditApplication.decision != "MANUAL_REVIEW", 1), else_=0)
    rows = (
        db.query(
            CreditApplication.applicant_group,
            func.count(CreditApplication.id).label("total"),
            func.sum(decided_case).label("decided"),
            func.sum(approved_case).label("approved"),
            func.avg(CreditApplication.default_probability).label("avg_prob"),
        )
        .group_by(CreditApplication.applicant_group)
        .order_by(CreditApplication.applicant_group.asc())
        .all()
    )

    cohorts = []
    for grp, total, decided, approved, avg_prob in rows:
        decided_n = int(decided or 0)
        approved_n = int(approved or 0)
        rate = round((approved_n / decided_n) * 100, 1) if decided_n > 0 else 0.0
        cohorts.append(
            {
                "group": grp,
                "count": int(total),
                "decided_count": decided_n,
                "approved_count": approved_n,
                "approval_rate_pct": rate,
                "mean_default_prob": round(float(avg_prob or 0.0), 4),
            }
        )

    rates = [c["approval_rate_pct"] for c in cohorts if c["decided_count"] > 0]
    ratio = round(min(rates) / max(rates), 4) if len(rates) >= 2 and max(rates) > 0 else None
    four_fifths_pass = (ratio >= 0.8) if ratio is not None else None
    return {
        "cohorts": cohorts,
        "disparate_impact_ratio": ratio,
        "four_fifths_pass": four_fifths_pass,
    }
