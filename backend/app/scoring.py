import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

FEATURE_NAMES = [
    "annual_income",
    "debt_to_income",
    "credit_history_months",
    "missed_payments",
    "utilization_pct",
    "loan_amount",
]

# Synthetic training baseline for reproducible explainable scorecard
_TRAIN_DF = pd.DataFrame([
    [95000, 0.18, 84, 0, 18, 15000, 0],
    [120000, 0.15, 120, 0, 12, 20000, 0],
    [72000, 0.28, 60, 0, 32, 18000, 0],
    [54000, 0.35, 42, 1, 45, 22000, 0],
    [38000, 0.52, 18, 2, 78, 25000, 1],
    [29000, 0.64, 12, 4, 88, 30000, 1],
    [42000, 0.48, 24, 3, 72, 28000, 1],
    [62000, 0.42, 36, 2, 65, 32000, 1],
], columns=FEATURE_NAMES + ["default"])

_SCALER = StandardScaler()
_X_SCALED = _SCALER.fit_transform(_TRAIN_DF[FEATURE_NAMES].values)
_MODEL = LogisticRegression(C=1.0, random_state=42)
_MODEL.fit(_X_SCALED, _TRAIN_DF["default"].values)
_MEAN_SCALED = _X_SCALED.mean(axis=0)


def validate_features(payload: dict) -> list[str]:
    errors = []
    if payload["annual_income"] <= 0:
        errors.append("annual_income must be > 0")
    if not (0.0 <= payload["debt_to_income"] <= 1.5):
        errors.append("debt_to_income must be between 0.0 and 1.5")
    if payload["credit_history_months"] < 0:
        errors.append("credit_history_months must be >= 0")
    if payload["missed_payments"] < 0:
        errors.append("missed_payments must be >= 0")
    if not (0.0 <= payload["utilization_pct"] <= 100.0):
        errors.append("utilization_pct must be between 0 and 100")
    if payload["loan_amount"] <= 0:
        errors.append("loan_amount must be > 0")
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
