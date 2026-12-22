import math
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

FEATURE_NAMES = [
    "annual_income",
    "debt_to_income",
    "credit_history_months",
    "missed_payments",
    "utilization_pct",
    "loan_amount",
]

MODEL_ID = "clf-logreg-v2"
MODEL_ALGORITHM = "LogisticRegression + LinearSHAP (Calibrated)"


def _generate_synthetic_credit_dataset(n_rows: int = 800) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    annual_income = np.clip(rng.lognormal(mean=11.05, sigma=0.45, size=n_rows), 18000, 350000)
    debt_to_income = np.clip(rng.beta(2.2, 4.2, size=n_rows) * 1.15, 0.03, 1.35)
    credit_history_months = np.clip(rng.gamma(shape=3.0, scale=22.0, size=n_rows).astype(int), 3, 360)
    missed_payments = np.clip(rng.poisson(lam=0.75, size=n_rows), 0, 12)
    utilization_pct = np.clip(rng.beta(2.0, 3.0, size=n_rows) * 100.0, 1.0, 99.0)
    loan_amount = np.clip(rng.lognormal(mean=9.8, sigma=0.55, size=n_rows), 2000, 150000)

    log_odds = (
        -1.2
        - 0.000018 * (annual_income - 65000)
        + 3.1 * (debt_to_income - 0.35)
        - 0.016 * (credit_history_months - 48)
        + 0.65 * missed_payments
        + 0.028 * (utilization_pct - 45)
        + 0.000022 * (loan_amount - 20000)
        + rng.normal(0.0, 0.45, size=n_rows)
    )
    probs = 1.0 / (1.0 + np.exp(-log_odds))
    defaults = rng.binomial(1, probs)

    return pd.DataFrame(
        {
            "annual_income": np.round(annual_income, 2),
            "debt_to_income": np.round(debt_to_income, 4),
            "credit_history_months": credit_history_months,
            "missed_payments": missed_payments,
            "utilization_pct": np.round(utilization_pct, 2),
            "loan_amount": np.round(loan_amount, 2),
            "default": defaults,
        }
    )


_DATASET = _generate_synthetic_credit_dataset(800)
DATASET_SIZE = len(_DATASET)

_X = _DATASET[FEATURE_NAMES].values
_y = _DATASET["default"].values
_X_train, _X_test, _y_train, _y_test = train_test_split(
    _X, _y, test_size=0.25, random_state=42, stratify=_y
)

_SCALER = StandardScaler()
_X_train_scaled = _SCALER.fit_transform(_X_train)
_X_test_scaled = _SCALER.transform(_X_test)

_MODEL = LogisticRegression(random_state=42, max_iter=1000)
_MODEL.fit(_X_train_scaled, _y_train)
_MEAN_SCALED = _X_train_scaled.mean(axis=0)

_TEST_PROBS = _MODEL.predict_proba(_X_test_scaled)[:, 1]
MODEL_AUC = round(float(roc_auc_score(_y_test, _TEST_PROBS)), 4)


def validate_features(payload: dict) -> list[str]:
    errors = []
    for f in FEATURE_NAMES:
        val = float(payload[f])
        if not math.isfinite(val):
            errors.append(f"{f} must be a finite number")
    if payload["annual_income"] <= 0 or payload["annual_income"] > 10_000_000:
        errors.append("annual_income must be between 0 and 10,000,000")
    if not (0.0 <= payload["debt_to_income"] <= 1.5):
        errors.append("debt_to_income must be between 0.0 and 1.5")
    if not (0 <= payload["credit_history_months"] <= 1200):
        errors.append("credit_history_months must be between 0 and 1200")
    if not (0 <= payload["missed_payments"] <= 120):
        errors.append("missed_payments must be between 0 and 120")
    if not (0.0 <= payload["utilization_pct"] <= 100.0):
        errors.append("utilization_pct must be between 0 and 100")
    if payload["loan_amount"] <= 0 or payload["loan_amount"] > 5_000_000:
        errors.append("loan_amount must be between 0 and 5,000,000")
    return errors


def score_and_explain(payload: dict) -> dict:
    row = np.array([[float(payload[f]) for f in FEATURE_NAMES]])
    scaled = _SCALER.transform(row)[0]
    prob = float(_MODEL.predict_proba(scaled.reshape(1, -1))[0][1])

    # Exact linear Shapley attributions in log-odds space: phi_i = w_i * (x_i - E[x_i])
    weights = _MODEL.coef_[0]
    shap_values = weights * (scaled - _MEAN_SCALED)
    explanations = [
        {"feature": name, "value": float(payload[name]), "shap_impact": round(float(val), 4)}
        for name, val in zip(FEATURE_NAMES, shap_values)
    ]
    explanations.sort(key=lambda e: abs(e["shap_impact"]), reverse=True)

    if prob < 0.25:
        band, decision = "LOW", "RECOMMENDED_APPROVE"
    elif prob < 0.50:
        band, decision = "MODERATE", "MANUAL_REVIEW"
    elif prob < 0.75:
        band, decision = "HIGH", "MANUAL_REVIEW"
    else:
        band, decision = "VERY_HIGH", "RECOMMENDED_DECLINE"

    return {
        "default_probability": round(prob, 4),
        "risk_band": band,
        "decision": decision,
        "explanations": explanations,
    }
