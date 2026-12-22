import { useCallback, useEffect, useState } from 'react';
import {
  fetchApplicationLogs,
  fetchApplications,
  fetchFairness,
  fetchMe,
  fetchModels,
  login,
  overrideApplication,
  submitApplication,
} from '../api';
import type {
  Application,
  AuthUser,
  DecisionLog,
  FairnessResponse,
  ModelVersion,
} from '../types';

const TOKEN_KEY = 'creditlens_token';

export function useCreditLens() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY));
  const [user, setUser] = useState<AuthUser | null>(null);
  const [authError, setAuthError] = useState('');
  const [authLoading, setAuthLoading] = useState(false);

  const [apps, setApps] = useState<Application[]>([]);
  const [fairness, setFairness] = useState<FairnessResponse>({
    cohorts: [],
    disparate_impact_ratio: null,
    four_fifths_pass: null,
  });
  const [models, setModels] = useState<ModelVersion[]>([]);
  const [selected, setSelected] = useState<Application | null>(null);
  const [logs, setLogs] = useState<DecisionLog[]>([]);
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [overriding, setOverriding] = useState(false);

  const refreshData = useCallback(async (activeToken: string, preferredId?: string) => {
    const [appsPage, fairRes, modelList] = await Promise.all([
      fetchApplications(activeToken),
      fetchFairness(activeToken),
      fetchModels(activeToken),
    ]);
    setApps(appsPage.items);
    setFairness(fairRes);
    setModels(modelList);
    setSelected((prev) => {
      const targetId = preferredId ?? prev?.id;
      if (targetId) {
        const match = appsPage.items.find((x) => x.id === targetId);
        if (match) return match;
      }
      return appsPage.items.length > 0 ? appsPage.items[0] : null;
    });
  }, []);

  useEffect(() => {
    if (!token) return;
    let cancelled = false;
    (async () => {
      try {
        const me = await fetchMe(token);
        if (!cancelled) {
          setUser(me);
          await refreshData(token);
        }
      } catch {
        if (!cancelled) {
          localStorage.removeItem(TOKEN_KEY);
          setToken(null);
          setUser(null);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [token, refreshData]);

  useEffect(() => {
    if (!token || !selected) {
      setLogs([]);
      return;
    }
    let cancelled = false;
    fetchApplicationLogs(token, selected.id)
      .then((data) => { if (!cancelled) setLogs(data); })
      .catch(() => { if (!cancelled) setLogs([]); });
    return () => { cancelled = true; };
  }, [token, selected]);

  async function handleLogin(email: string, password: string) {
    setAuthLoading(true);
    setAuthError('');
    try {
      const res = await login(email, password);
      localStorage.setItem(TOKEN_KEY, res.access_token);
      setToken(res.access_token);
      setUser(res.user);
      await refreshData(res.access_token);
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setAuthLoading(false);
    }
  }

  function handleLogout() {
    localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setUser(null);
    setApps([]);
    setSelected(null);
    setLogs([]);
    setStatusMsg('');
    setErrorMsg('');
  }

  async function handleSubmitApp(payload: Parameters<typeof submitApplication>[1]) {
    if (!token) return;
    setSubmitting(true);
    setErrorMsg('');
    setStatusMsg('');
    try {
      const created = await submitApplication(token, payload);
      await refreshData(token, created.id);
      setStatusMsg(`Assessed ${created.applicant_name}: ${created.risk_band}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to score application');
    } finally {
      setSubmitting(false);
    }
  }

  async function handleOverride(decision: 'APPROVED' | 'DECLINED', rationale: string) {
    if (!token || !selected) return;
    setOverriding(true);
    setErrorMsg('');
    setStatusMsg('');
    try {
      const res = await overrideApplication(token, selected.id, decision, rationale);
      await refreshData(token, res.application.id);
      const updatedLogs = await fetchApplicationLogs(token, res.application.id);
      setLogs(updatedLogs);
      setStatusMsg(`Overridden ${res.application.applicant_name} to ${decision}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Override failed');
    } finally {
      setOverriding(false);
    }
  }

  return {
    token, user, authError, authLoading,
    apps, fairness, models, selected, setSelected,
    logs, statusMsg, errorMsg, submitting, overriding,
    handleLogin, handleLogout, handleSubmitApp, handleOverride,
  };
}
