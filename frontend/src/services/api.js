const API_BASE = import.meta.env.VITE_API_URL || "";

export function getStoredClientToken() {
  let token = localStorage.getItem("dhanadisha_client_token");
  if (!token) {
    token = `farmer-${Math.random().toString(36).slice(2, 10)}-${Date.now().toString(36)}`;
    localStorage.setItem("dhanadisha_client_token", token);
  }
  return token;
}

export function isDemoModeActive() {
  return localStorage.getItem("dhanadisha_demo_mode") === "true";
}

export function setDemoModeActive(enabled) {
  localStorage.setItem("dhanadisha_demo_mode", enabled ? "true" : "false");
}

export function getActiveToken() {
  return isDemoModeActive() ? "demo-household" : getStoredClientToken();
}

async function request(path, options = {}, cacheKey = null) {
  const token = getActiveToken();
  const headers = {
    "Content-Type": "application/json",
    "X-Client-Token": token,
    ...(options.headers || {}),
  };

  try {
    const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    if (!res.ok) {
      let msg = `Request failed (${res.status})`;
      try {
        const err = await res.json();
        msg = err.detail ? (typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail)) : msg;
      } catch {}
      throw new Error(msg);
    }
    const data = await res.json();
    if (cacheKey) {
      try {
        localStorage.setItem(`dhanadisha_cache_${cacheKey}`, JSON.stringify(data));
      } catch {}
    }
    return data;
  } catch (err) {
    if (cacheKey) {
      const cached = localStorage.getItem(`dhanadisha_cache_${cacheKey}`);
      if (cached) {
        return { ...JSON.parse(cached), _fromOfflineCache: true };
      }
    }
    throw err;
  }
}

export const api = {
  getProfile: () => request("/api/profile", {}, "profile"),
  completeOnboarding: (payload) => request("/api/profile/onboarding", { method: "POST", body: JSON.stringify(payload) }),
  updateProfile: (payload) => request("/api/profile", { method: "PUT", body: JSON.stringify(payload) }),
  updateLanguagePrefs: (payload) => request("/api/profile/language", { method: "PUT", body: JSON.stringify(payload) }),
  getDashboard: () => request("/api/profile/dashboard", {}, "dashboard"),
  deleteProfile: () => request("/api/profile", { method: "DELETE" }),

  getBudget: (mode = "all") => request(`/api/budget?budget_mode=${mode}`, {}, `budget_${mode}`),
  addIncome: (payload) => request("/api/budget/incomes", { method: "POST", body: JSON.stringify(payload) }),
  updateIncome: (id, payload) => request(`/api/budget/incomes/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteIncome: (id) => request(`/api/budget/incomes/${id}`, { method: "DELETE" }),
  addExpense: (payload) => request("/api/budget/expenses", { method: "POST", body: JSON.stringify(payload) }),
  updateExpense: (id, payload) => request(`/api/budget/expenses/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteExpense: (id) => request(`/api/budget/expenses/${id}`, { method: "DELETE" }),
  addAgriculturalCycle: (payload) => request("/api/budget/agricultural", { method: "POST", body: JSON.stringify(payload) }),
  deleteAgriculturalCycle: (id) => request(`/api/budget/agricultural/${id}`, { method: "DELETE" }),

  getSavings: () => request("/api/savings", {}, "savings"),
  createGoal: (payload) => request("/api/savings", { method: "POST", body: JSON.stringify(payload) }),
  depositGoal: (id, payload) => request(`/api/savings/${id}/deposit`, { method: "POST", body: JSON.stringify(payload) }),
  deleteGoal: (id) => request(`/api/savings/${id}`, { method: "DELETE" }),

  getLoans: () => request("/api/loans", {}, "loans"),
  calculateLoan: (payload) => request("/api/loans/calculate", { method: "POST", body: JSON.stringify(payload) }),
  compareLoans: (payload) => request("/api/loans/compare", { method: "POST", body: JSON.stringify(payload) }),
  deleteLoan: (id) => request(`/api/loans/${id}`, { method: "DELETE" }),

  getLearning: () => request("/api/learning", {}, "learning"),
  submitLessonQuiz: (id, answers) => request(`/api/learning/lessons/${id}/quiz`, { method: "POST", body: JSON.stringify({ answers }) }),
  completeLesson: (id) => request(`/api/learning/lessons/${id}/complete`, { method: "POST" }),

  getSchemes: () => request("/api/schemes", {}, "schemes"),
  runSchemeBridge: (payload) => request("/api/schemes/schemebridge", { method: "POST", body: JSON.stringify(payload) }),

  getSimulations: () => request("/api/simulations", {}, "simulations"),
  runSimulation: (payload) => request("/api/simulations/run", { method: "POST", body: JSON.stringify(payload) }),

  getFraudCenter: () => request("/api/fraud", {}, "fraud"),
  analyzeFraudMessage: (payload) => request("/api/fraud/analyze", { method: "POST", body: JSON.stringify(payload) }),
  submitFraudQuiz: (payload) => request("/api/fraud/quiz", { method: "POST", body: JSON.stringify(payload) }),

  getAssessments: () => request("/api/assessments", {}, "assessments"),
  submitAssessment: (payload) => request("/api/assessments/submit", { method: "POST", body: JSON.stringify(payload) }),
  getHealthChecks: () => request("/api/assessments/health-check", {}, "health_checks"),
  createHealthCheck: (payload) => request("/api/assessments/health-check", { method: "POST", body: JSON.stringify(payload) }),

  getCalendar: () => request("/api/calendar", {}, "calendar"),
  createReminder: (payload) => request("/api/calendar", { method: "POST", body: JSON.stringify(payload) }),
  toggleReminder: (id) => request(`/api/calendar/${id}/toggle`, { method: "PATCH" }),
  deleteReminder: (id) => request(`/api/calendar/${id}`, { method: "DELETE" }),

  askVoiceSaathi: (payload) => request("/api/assistant/ask", { method: "POST", body: JSON.stringify(payload) }),

  downloadCsvReport: async (endpoint, filename) => {
    const token = getActiveToken();
    const res = await fetch(`${API_BASE}${endpoint}`, { headers: { "X-Client-Token": token } });
    if (!res.ok) throw new Error("Failed to download report.");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  },
};
