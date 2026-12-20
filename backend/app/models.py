import os
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://creditlens:creditlens_dev_password@127.0.0.1:15605/creditlens",
)
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CreditModelVersion(Base):
    __tablename__ = "credit_model_versions"
    id = Column(String, primary_key=True)
    algorithm = Column(String, nullable=False)
    auc_score = Column(Float, nullable=False)
    status = Column(String, nullable=False, default="ACTIVE")
    trained_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class CreditApplication(Base):
    __tablename__ = "credit_applications"
    id = Column(String, primary_key=True)
    applicant_name = Column(String, nullable=False)
    applicant_group = Column(String, nullable=False)  # GROUP_A, GROUP_B (for fairness parity)
    annual_income = Column(Float, nullable=False)
    debt_to_income = Column(Float, nullable=False)
    credit_history_months = Column(Integer, nullable=False)
    missed_payments = Column(Integer, nullable=False)
    utilization_pct = Column(Float, nullable=False)
    loan_amount = Column(Float, nullable=False)
    default_probability = Column(Float, nullable=False)
    risk_band = Column(String, nullable=False)  # LOW, MODERATE, HIGH, VERY_HIGH
    explanations_json = Column(Text, nullable=False)
    decision = Column(String, nullable=False)  # RECOMMENDED_APPROVE, MANUAL_REVIEW, RECOMMENDED_DECLINE, APPROVED, DECLINED
    model_version_id = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class CreditDecisionLog(Base):
    __tablename__ = "credit_decision_logs"
    id = Column(String, primary_key=True)
    application_id = Column(String, nullable=False)
    previous_decision = Column(String, nullable=False)
    new_decision = Column(String, nullable=False)
    actor = Column(String, nullable=False)
    rationale = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
