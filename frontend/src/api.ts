import type {
  Application,
  AuthUser,
  DecisionLog,
  FairnessResponse,
  ModelVersion,
} from './types';

export const API_BASE =
  (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/+$/, '') ||
  'http://127.0.0.1:14205/api/v1';

function extractErrorMessage(body: unknown, status: number): string {
  if (body && typeof body === 'object' && 'detail' in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((d) =>
          d && typeof d === 'object' && 'msg' in d
            ? `${Array.isArray((d as { loc?: unknown[] }).loc) ? (d as { loc: unknown[] }).loc.slice(-1)[0] : 'field'}: ${(d as { msg: string }).msg}`
            : JSON.stringify(d)
        )
        .join('; ');
    }
  }
  return `Request failed with status ${status}`;
}

async function apiFetch<T>(
  path: string,
  token: string | null,
  options: RequestInit = {}
): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const text = await res.text();
  let parsed: unknown = null;
  if (text) {
    try {
      parsed = JSON.parse(text);
    } catch {
      parsed = { detail: text };
    }
  }
  if (!res.ok) {
    throw new Error(extractErrorMessage(parsed, res.status));
  }
  return parsed as T;
}

export function login(email: string, password: string) {
  return apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', null, {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
}

export function fetchMe(token: string) {
  return apiFetch<AuthUser>('/auth/me', token);
}

export function fetchModels(token: string) {
  return apiFetch<ModelVersion[]>('/models', token);
}

export function fetchApplications(token: string, limit = 50, offset = 0) {
  return apiFetch<{ items: Application[]; total: number }>(
    `/applications?limit=${limit}&offset=${offset}`,
    token
  );
}

export function submitApplication(
  token: string,
  payload: {
    applicant_name: string;
    applicant_group: 'GROUP_A' | 'GROUP_B' | 'GROUP_C';
    annual_income: number;
    debt_to_income: number;
    credit_history_months: number;
    missed_payments: number;
    utilization_pct: number;
    loan_amount: number;
  }
) {
  return apiFetch<Application>('/applications', token, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function overrideApplication(
  token: string,
  appId: string,
  decision: 'APPROVED' | 'DECLINED',
  rationale: string
) {
  return apiFetch<{ application: Application; log: DecisionLog }>(
    `/applications/${appId}/override`,
    token,
    {
      method: 'POST',
      body: JSON.stringify({ decision, rationale }),
    }
  );
}

export function fetchApplicationLogs(token: string, appId: string) {
  return apiFetch<DecisionLog[]>(`/applications/${appId}/logs`, token);
}

export function fetchFairness(token: string) {
  return apiFetch<FairnessResponse>('/fairness', token);
}
