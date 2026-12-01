import React, { useEffect, useState } from "react";
import { Activity, Download, FileText, Save, User } from "lucide-react";
import FinancialCalendarPanel from "../components/FinancialCalendarPanel";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

export default function FinancialProfile() {
  const { profile, loadProfile, showToast, t } = useApp();
  const [form, setForm] = useState(null);
  const [hcForm, setHcForm] = useState({
    monthly_household_income: 10000,
    seasonal_agricultural_income: 60000,
    household_expenses: 7500,
    farming_expenses: 22000,
    existing_loans_monthly: 1000,
    existing_loans_total: 20000,
    current_savings: 15000,
    emergency_fund_amount: 8000,
    keeps_written_budget: true,
    knows_interest_rates: true,
    verified_digital_safety: true,
  });
  const [healthHistory, setHealthHistory] = useState([]);
  const [latestReport, setLatestReport] = useState(null);

  useEffect(() => {
    if (profile) {
      setForm({
        display_name: profile.display_name,
        background: profile.background,
        learning_level: profile.learning_level,
        household_name: profile.household_profile.household_name,
        state: profile.household_profile.state,
        district: profile.household_profile.district || "",
        household_members: profile.household_profile.household_members,
        farming_category: profile.household_profile.farming_category,
        land_acres: profile.household_profile.land_acres,
        primary_crops: profile.household_profile.primary_crops,
        monthly_household_income: profile.financial_profile.monthly_household_income,
        seasonal_agricultural_income: profile.financial_profile.seasonal_agricultural_income,
        farming_expenses: profile.financial_profile.farming_expenses,
        household_expenses: profile.financial_profile.household_expenses,
        existing_loans: profile.financial_profile.existing_loans,
        current_savings: profile.financial_profile.current_savings,
        emergency_fund_amount: profile.financial_profile.emergency_fund_amount,
      });
      setHcForm((prev) => ({
        ...prev,
        monthly_household_income: profile.financial_profile.monthly_household_income || prev.monthly_household_income,
        seasonal_agricultural_income: profile.financial_profile.seasonal_agricultural_income || prev.seasonal_agricultural_income,
        household_expenses: profile.financial_profile.household_expenses || prev.household_expenses,
        farming_expenses: profile.financial_profile.farming_expenses || prev.farming_expenses,
        existing_loans_total: profile.financial_profile.existing_loans || prev.existing_loans_total,
        current_savings: profile.financial_profile.current_savings || prev.current_savings,
        emergency_fund_amount: profile.financial_profile.emergency_fund_amount || prev.emergency_fund_amount,
      }));
    }
    api.getHealthChecks().then((res) => setHealthHistory(res.reports || [])).catch(() => {});
  }, [profile]);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    try {
      await api.updateProfile({
        ...form,
        household_members: Number(form.household_members),
        land_acres: Number(form.land_acres),
        monthly_household_income: Number(form.monthly_household_income),
        seasonal_agricultural_income: Number(form.seasonal_agricultural_income),
        farming_expenses: Number(form.farming_expenses),
        household_expenses: Number(form.household_expenses),
        existing_loans: Number(form.existing_loans),
        current_savings: Number(form.current_savings),
        emergency_fund_amount: Number(form.emergency_fund_amount),
      });
      await loadProfile();
      showToast("Profile updated and saved to database");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const runHealthCheck = async (e) => {
    e.preventDefault();
    try {
      const res = await api.createHealthCheck({
        ...hcForm,
        monthly_household_income: Number(hcForm.monthly_household_income),
        seasonal_agricultural_income: Number(hcForm.seasonal_agricultural_income),
        household_expenses: Number(hcForm.household_expenses),
        farming_expenses: Number(hcForm.farming_expenses),
        existing_loans_monthly: Number(hcForm.existing_loans_monthly),
        existing_loans_total: Number(hcForm.existing_loans_total),
        current_savings: Number(hcForm.current_savings),
        emergency_fund_amount: Number(hcForm.emergency_fund_amount),
      });
      setLatestReport(res);
      const list = await api.getHealthChecks();
      setHealthHistory(list.reports || []);
      showToast("Farmer Financial Health Check completed!");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!form) return null;

  return (
    <div className="space-y-6">
      {/* Editable Profile Card */}
      <form onSubmit={handleSaveProfile} className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF]">
        <div className="flex items-center justify-between gap-3 mb-4">
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-[#145A43]" />
            <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.profileTitle")}</h2>
          </div>
          <button
            type="submit"
            className="px-4 py-2 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center gap-2 hover:bg-[#218C68]"
          >
            <Save className="w-4 h-4" />
            <span>{t("common.save")}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {[
            { label: "Display Name", key: "display_name", type: "text" },
            { label: "Household Name", key: "household_name", type: "text" },
            { label: "State", key: "state", type: "text" },
            { label: "Primary Crops", key: "primary_crops", type: "text" },
            { label: "Members", key: "household_members", type: "number" },
            { label: "Land (Acres)", key: "land_acres", type: "number" },
            { label: "Monthly Income (₹)", key: "monthly_household_income", type: "number" },
            { label: "Seasonal Farm Income (₹)", key: "seasonal_agricultural_income", type: "number" },
            { label: "Monthly Home Expenses (₹)", key: "household_expenses", type: "number" },
            { label: "Seasonal Farm Expenses (₹)", key: "farming_expenses", type: "number" },
            { label: "Existing Loans (₹)", key: "existing_loans", type: "number" },
            { label: "Current Savings (₹)", key: "current_savings", type: "number" },
          ].map((f) => (
            <div key={f.key}>
              <label className="text-xs font-bold text-gray-600">{f.label}</label>
              <input
                type={f.type}
                min={f.type === "number" ? "0" : undefined}
                step="any"
                value={form[f.key]}
                onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300 text-sm"
              />
            </div>
          ))}
        </div>
      </form>

      {/* Farmer Financial Health Check */}
      <div className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF]">
        <div className="flex items-center gap-2 mb-2">
          <Activity className="w-5 h-5 text-[#218C68]" />
          <h3 className="text-lg font-extrabold text-[#19324D]">Farmer Financial Health Check</h3>
        </div>
        <p className="text-xs text-gray-600 mb-4">
          Generate an easy-to-understand household resilience report and repeat anytime to compare progress.
        </p>

        <form onSubmit={runHealthCheck} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mb-5">
          {[
            { label: "Monthly Household Income (₹)", key: "monthly_household_income" },
            { label: "Seasonal Agricultural Income (₹)", key: "seasonal_agricultural_income" },
            { label: "Monthly Household Expenses (₹)", key: "household_expenses" },
            { label: "Seasonal Farming Expenses (₹)", key: "farming_expenses" },
            { label: "Monthly Loan EMI / Repayments (₹)", key: "existing_loans_monthly" },
            { label: "Total Existing Loans (₹)", key: "existing_loans_total" },
            { label: "Current Total Savings (₹)", key: "current_savings" },
            { label: "Emergency Reserve (₹)", key: "emergency_fund_amount" },
          ].map((f) => (
            <div key={f.key}>
              <label className="text-xs font-bold text-gray-700">{f.label}</label>
              <input
                type="number"
                min="0"
                value={hcForm[f.key]}
                onChange={(e) => setHcForm({ ...hcForm, [f.key]: e.target.value })}
                className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300 text-sm"
              />
            </div>
          ))}

          <div className="sm:col-span-2 lg:col-span-4 flex flex-wrap gap-4 pt-1">
            <label className="flex items-center gap-2 text-xs font-bold">
              <input
                type="checkbox"
                checked={hcForm.keeps_written_budget}
                onChange={(e) => setHcForm({ ...hcForm, keeps_written_budget: e.target.checked })}
                className="accent-[#145A43]"
              />
              <span>Keeps written monthly/seasonal budget</span>
            </label>
            <label className="flex items-center gap-2 text-xs font-bold">
              <input
                type="checkbox"
                checked={hcForm.knows_interest_rates}
                onChange={(e) => setHcForm({ ...hcForm, knows_interest_rates: e.target.checked })}
                className="accent-[#145A43]"
              />
              <span>Understands loan interest & EMI</span>
            </label>
            <label className="flex items-center gap-2 text-xs font-bold">
              <input
                type="checkbox"
                checked={hcForm.verified_digital_safety}
                onChange={(e) => setHcForm({ ...hcForm, verified_digital_safety: e.target.checked })}
                className="accent-[#145A43]"
              />
              <span>Follows UPI / OTP safety rules</span>
            </label>
          </div>

          <div className="sm:col-span-2 lg:col-span-4">
            <button
              type="submit"
              className="px-5 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm hover:bg-[#218C68]"
            >
              Generate Financial Health Report
            </button>
          </div>
        </form>

        {latestReport && (
          <div className="p-5 rounded-2xl bg-[#E9F5EF] border border-[#218C68]/30 space-y-3 mb-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="font-extrabold text-[#145A43] text-lg">
                Report Result: {latestReport.overall_score}/100 — {latestReport.overall_status}
              </h4>
              <span className="text-xs text-gray-600">{new Date(latestReport.created_at).toLocaleString()}</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
              <div className="bg-white p-3 rounded-xl"><strong>1. Income:</strong> {latestReport.report_sections.income_overview}</div>
              <div className="bg-white p-3 rounded-xl"><strong>2. Expenditure:</strong> {latestReport.report_sections.expenditure_overview}</div>
              <div className="bg-white p-3 rounded-xl"><strong>3. Savings:</strong> {latestReport.report_sections.savings_status}</div>
              <div className="bg-white p-3 rounded-xl"><strong>4. Loans:</strong> {latestReport.report_sections.loan_obligations}</div>
              <div className="bg-white p-3 rounded-xl"><strong>5. Emergency:</strong> {latestReport.report_sections.emergency_preparedness}</div>
              <div className="bg-white p-3 rounded-xl"><strong>6. Awareness:</strong> {latestReport.report_sections.financial_awareness}</div>
            </div>
            <div className="bg-white p-3.5 rounded-xl text-sm">
              <strong>Practical Suggestions:</strong>
              <ul className="list-disc pl-5 mt-1 space-y-1 text-xs text-gray-700">
                {latestReport.report_sections.practical_suggestions.map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>
            <p className="text-xs text-gray-700 italic">{latestReport.report_sections.limitations}</p>
          </div>
        )}

        {healthHistory.length > 0 && (
          <div>
            <h4 className="font-bold text-sm text-[#19324D] mb-2">Previous Health Check Comparison ({healthHistory.length})</h4>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              {healthHistory.slice(0, 6).map((h) => (
                <div key={h.id} className="p-3 rounded-xl bg-[#F4F6F5] text-xs flex justify-between items-center">
                  <div>
                    <div className="font-bold text-[#145A43]">{h.overall_score}/100 ({h.overall_status})</div>
                    <div className="text-gray-500">{new Date(h.created_at).toLocaleDateString()}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Reports Centre */}
      <div className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF]">
        <div className="flex items-center gap-2 mb-3">
          <FileText className="w-5 h-5 text-[#145A43]" />
          <h3 className="text-lg font-extrabold text-[#19324D]">Reports Centre</h3>
        </div>
        <p className="text-xs text-gray-600 mb-4">Download structured reports for your household records or family review.</p>
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={() => api.downloadCsvReport("/api/budget/report", "dhanadisha_budget_report.csv")}
            className="px-4 py-2.5 rounded-xl bg-[#E9F5EF] text-[#145A43] font-bold text-xs flex items-center gap-2 hover:bg-[#d7ede1]"
          >
            <Download className="w-4 h-4" />
            <span>Household Budget Report (CSV)</span>
          </button>
          <button
            type="button"
            onClick={() => api.downloadCsvReport("/api/assessments/report", "dhanadisha_learning_report.csv")}
            className="px-4 py-2.5 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/40 text-[#19324D] font-bold text-xs flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            <span>Learning Progress Report (CSV)</span>
          </button>
        </div>
      </div>

      {/* Financial Calendar */}
      <FinancialCalendarPanel />
    </div>
  );
}
