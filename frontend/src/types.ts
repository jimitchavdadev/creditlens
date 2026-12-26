export type UserRole = 'UNDERWRITER' | 'ANALYST' | 'ADMIN';

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
}

export interface Explanation {
  feature: string;
  value: number;
  shap_impact: number;
}

export interface Application {
  id: string;
  applicant_name: string;
  applicant_group: 'GROUP_A' | 'GROUP_B' | 'GROUP_C';
  annual_income: number;
  debt_to_income: number;
  credit_history_months: number;
  missed_payments: number;
  utilization_pct: number;
  loan_amount: number;
  default_probability: number;
  risk_band: string;
  decision: string;
  model_version_id: string;
  created_by?: string | null;
  created_at?: string | null;
  explanations: Explanation[];
}

export interface DecisionLog {
  id: string;
  application_id: string;
  previous_decision: string;
  new_decision: string;
  actor: string;
  rationale: string;
  created_at: string | null;
}

export interface FairnessCohort {
  group: string;
  count: number;
  decided_count: number;
  approved_count: number;
  approval_rate_pct: number;
  mean_default_prob: number;
}

export interface FairnessResponse {
  cohorts: FairnessCohort[];
  disparate_impact_ratio: number | null;
  four_fifths_pass: boolean | null;
}

export interface ModelVersion {
  id: string;
  algorithm: string;
  auc_score: number;
  dataset_size: number;
  status: string;
  trained_at: string | null;
}
