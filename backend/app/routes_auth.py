import logging
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import (
    client_ip_from_request,
    create_access_token,
    get_current_user,
    get_db,
    login_rate_limiter,
    verify_password,
)
from app.models import CreditModelVersion, User
from app.schemas import LoginRequest

logger = logging.getLogger("creditlens.auth")
auth_router = APIRouter(prefix="/api/v1")


@auth_router.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "service": "creditlens-api", "database": "connected"}
    except Exception:
        logger.exception("Healthcheck database query failed")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "degraded", "service": "creditlens-api", "database": "unavailable"},
        )


@auth_router.post("/auth/login")
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    login_rate_limiter.check(client_ip_from_request(request))
    user = db.query(User).filter(User.email == req.email.strip().lower(), User.is_active.is_(True)).first()
    if not user or not verify_password(req.password, user.password_salt, user.password_hash):
        logger.warning("Failed login attempt for email=%s", req.email)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user)
    logger.info("User authenticated email=%s role=%s", user.email, user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role},
    }


@auth_router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role}


@auth_router.get("/models")
def list_models(_: User = Depends(get_current_user), db: Session = Depends(get_db)):
    models = db.query(CreditModelVersion).order_by(CreditModelVersion.trained_at.desc()).all()
    return [
        {
            "id": m.id,
            "algorithm": m.algorithm,
            "auc_score": m.auc_score,
            "dataset_size": m.dataset_size,
            "status": m.status,
            "trained_at": m.trained_at.isoformat() if m.trained_at else None,
        }
        for m in models
    ]
