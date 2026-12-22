from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

ApplicantGroup = Literal["GROUP_A", "GROUP_B", "GROUP_C"]
OverrideDecision = Literal["APPROVED", "DECLINED"]

FiniteIncome = Annotated[float, Field(allow_inf_nan=False, gt=0, le=10_000_000)]
FiniteDti = Annotated[float, Field(allow_inf_nan=False, ge=0.0, le=1.5)]
FiniteUtil = Annotated[float, Field(allow_inf_nan=False, ge=0.0, le=100.0)]
FiniteLoan = Annotated[float, Field(allow_inf_nan=False, gt=0, le=5_000_000)]


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=200)


class ApplicationIntake(BaseModel):
    model_config = ConfigDict(extra="forbid")

    applicant_name: str = Field(min_length=1, max_length=120)
    applicant_group: ApplicantGroup = "GROUP_A"
    annual_income: FiniteIncome
    debt_to_income: FiniteDti
    credit_history_months: int = Field(ge=0, le=1200)
    missed_payments: int = Field(ge=0, le=120)
    utilization_pct: FiniteUtil
    loan_amount: FiniteLoan

    @field_validator("applicant_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("applicant_name must not be empty or whitespace")
        return cleaned


class OverrideRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: OverrideDecision
    rationale: str = Field(min_length=3, max_length=1000)

    @field_validator("rationale")
    @classmethod
    def validate_rationale(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 3:
            raise ValueError("rationale must be at least 3 non-whitespace characters")
        return cleaned
