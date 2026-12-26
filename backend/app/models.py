from datetime import datetime, timezone
from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

JSON_VARIANT = JSON().with_variant(JSONB(), "postgresql")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('UNDERWRITER', 'ANALYST', 'ADMIN')", name="ck_users_role"),
    )

    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    password_salt = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class CreditModelVersion(Base):
    __tablename__ = "credit_model_versions"
    __table_args__ = (
        CheckConstraint("auc_score >= 0.0 AND auc_score <= 1.0", name="ck_model_auc"),
        CheckConstraint("status IN ('ACTIVE', 'ARCHIVED')", name="ck_model_status"),
    )

    id = Column(String, primary_key=True)
    algorithm = Column(String, nullable=False)
    auc_score = Column(Float, nullable=False)
    dataset_size = Column(Integer, nullable=False, default=600)
    status = Column(String, nullable=False, default="ACTIVE")
    trained_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class CreditApplication(Base):
    __tablename__ = "credit_applications"
    __table_args__ = (
        CheckConstraint("applicant_group IN ('GROUP_A', 'GROUP_B', 'GROUP_C')", name="ck_app_group"),
        CheckConstraint("annual_income > 0", name="ck_app_income"),
        CheckConstraint("debt_to_income >= 0.0 AND debt_to_income <= 1.5", name="ck_app_dti"),
        CheckConstraint("credit_history_months >= 0", name="ck_app_history"),
        CheckConstraint("missed_payments >= 0", name="ck_app_missed"),
        CheckConstraint("utilization_pct >= 0.0 AND utilization_pct <= 100.0", name="ck_app_util"),
        CheckConstraint("loan_amount > 0", name="ck_app_loan"),
        CheckConstraint("default_probability >= 0.0 AND default_probability <= 1.0", name="ck_app_prob"),
        CheckConstraint("risk_band IN ('LOW', 'MODERATE', 'HIGH', 'VERY_HIGH')", name="ck_app_band"),
        CheckConstraint(
            "decision IN ('RECOMMENDED_APPROVE', 'MANUAL_REVIEW', 'RECOMMENDED_DECLINE', 'APPROVED', 'DECLINED')",
            name="ck_app_decision",
        ),
        Index("ix_credit_applications_created_at", "created_at"),
    )

    id = Column(String, primary_key=True)
    applicant_name = Column(String(120), nullable=False)
    applicant_group = Column(String(32), nullable=False)
    annual_income = Column(Float, nullable=False)
    debt_to_income = Column(Float, nullable=False)
    credit_history_months = Column(Integer, nullable=False)
    missed_payments = Column(Integer, nullable=False)
    utilization_pct = Column(Float, nullable=False)
    loan_amount = Column(Float, nullable=False)
    default_probability = Column(Float, nullable=False)
    risk_band = Column(String(32), nullable=False)
    explanations_json = Column(JSON_VARIANT, nullable=False)
    decision = Column(String(32), nullable=False)
    model_version_id = Column(
        String, ForeignKey("credit_model_versions.id"), nullable=False, index=True
    )
    created_by = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    logs = relationship("CreditDecisionLog", back_populates="application", cascade="all, delete-orphan")


class CreditDecisionLog(Base):
    __tablename__ = "credit_decision_logs"

    id = Column(String, primary_key=True)
    application_id = Column(
        String, ForeignKey("credit_applications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    previous_decision = Column(String(32), nullable=False)
    new_decision = Column(String(32), nullable=False)
    actor = Column(String, nullable=False)
    rationale = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    application = relationship("CreditApplication", back_populates="logs")
