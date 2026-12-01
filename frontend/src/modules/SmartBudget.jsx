import React, { useEffect, useState } from "react";
import { Download, Edit3, Plus, Sprout, Trash2 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

const AG_INCOME_CATS = ["Crop sales", "Dairy income", "Poultry income", "Livestock income", "Other agricultural activities"];
const NON_AG_INCOME_CATS = ["Salary", "Labour income", "Small business", "Other household income"];
const HOUSEHOLD_EXP_CATS = ["Food", "Education", "Healthcare", "Electricity", "Transportation", "Housing", "Communication", "Other expenses"];
const AG_EXP_CATS = ["Seeds", "Fertilisers", "Pesticides", "Irrigation", "Equipment", "Labour", "Transportation", "Machinery maintenance", "Other farming expenses"];
const LOAN_EXP_CATS = ["Existing loan repayments", "Interest payments", "Other debt obligations"];
const COLORS = ["#145A43", "#218C68", "#E9A23B", "#19324D", "#4CA68A", "#72B8A1", "#A3D3C3"];

export default function SmartBudget() {
  const { showToast, t } = useApp();
  const [mode, setMode] = useState("all");
  const [data, setData] = useState(null);
  const [editingIncomeId, setEditingIncomeId] = useState(null);
  const [editingExpenseId, setEditingExpenseId] = useState(null);

  const [incForm, setIncForm] = useState({
    title: "",
    income_group: "agricultural",
    category: "Crop sales",
    amount: "",
    budget_mode: "monthly",
    month_index: 1,
    season_name: "Kharif",
  });

  const [expForm, setExpForm] = useState({
    title: "",
    expense_group: "household",
    category: "Food",
    amount: "",
    budget_mode: "monthly",
    month_index: 1,
  });

  const [cropForm, setCropForm] = useState({
    season: "Kharif",
    crop_name: "",
    sowing_month: 6,
    harvest_month: 10,
    pre_harvest_cost: "",
    expected_harvest_income: "",
    waiting_months: 4,
  });

  const load = async (m = mode) => {
    try {
      const res = await api.getBudget(m);
      setData(res);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  useEffect(() => {
    load(mode);
  }, [mode]);

  const handleSaveIncome = async (e) => {
    e.preventDefault();
    if (!incForm.title.trim() || Number(incForm.amount) <= 0) {
      showToast("Enter a valid title and positive income amount.", "error");
      return;
    }
    const payload = { ...incForm, amount: Number(incForm.amount), month_index: Number(incForm.month_index) };
    try {
      if (editingIncomeId) {
        await api.updateIncome(editingIncomeId, payload);
        setEditingIncomeId(null);
        showToast("Income entry updated");
      } else {
        await api.addIncome(payload);
        showToast("Income entry saved");
      }
      setIncForm({ ...incForm, title: "", amount: "" });
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleSaveExpense = async (e) => {
    e.preventDefault();
    if (!expForm.title.trim() || Number(expForm.amount) <= 0) {
      showToast("Enter a valid title and positive expense amount.", "error");
      return;
    }
    const payload = { ...expForm, amount: Number(expForm.amount), month_index: Number(expForm.month_index) };
    try {
      if (editingExpenseId) {
        await api.updateExpense(editingExpenseId, payload);
        setEditingExpenseId(null);
        showToast("Expense entry updated");
      } else {
        await api.addExpense(payload);
        showToast("Expense entry saved");
      }
      setExpForm({ ...expForm, title: "", amount: "" });
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleSaveCrop = async (e) => {
    e.preventDefault();
    if (!cropForm.crop_name.trim()) {
      showToast("Enter crop name.", "error");
      return;
    }
    try {
      await api.addAgriculturalCycle({
        ...cropForm,
        sowing_month: Number(cropForm.sowing_month),
        harvest_month: Number(cropForm.harvest_month),
        pre_harvest_cost: Number(cropForm.pre_harvest_cost || 0),
        expected_harvest_income: Number(cropForm.expected_harvest_income || 0),
        waiting_months: Number(cropForm.waiting_months),
      });
      setCropForm({ ...cropForm, crop_name: "", pre_harvest_cost: "", expected_harvest_income: "" });
      showToast("Seasonal crop timeline added");
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const s = data.summary;
  const cf = data.seasonal_cashflow;
  const expCats = expForm.expense_group === "household" ? HOUSEHOLD_EXP_CATS : expForm.expense_group === "agricultural" ? AG_EXP_CATS : LOAN_EXP_CATS;
  const incCats = incForm.income_group === "agricultural" ? AG_INCOME_CATS : NON_AG_INCOME_CATS;

  const compareChartData = [
    { name: "Monthly Budget", Income: data.monthly_summary.total_income, Expenses: data.monthly_summary.total_expenses },
    { name: "Seasonal Budget", Income: data.seasonal_summary.total_income, Expenses: data.seasonal_summary.total_expenses },
  ];

  return (
    <div className="space-y-6">
      {/* Mode Switch & Report Download */}
      <div className="card-surface bg-white rounded-2xl p-5 shadow-sm border border-[#E9F5EF] flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.budgetTitle")}</h2>
          <p className="text-xs text-gray-600">Separate farm & household cashflows and plan across harvest waiting periods.</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {[
            { id: "all", label: "Combined" },
            { id: "monthly", label: "Monthly Budget" },
            { id: "seasonal", label: "Seasonal Agricultural" },
          ].map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => setMode(m.id)}
              className={`px-3.5 py-2 rounded-xl text-xs font-bold ${
                mode === m.id ? "bg-[#145A43] text-white" : "bg-[#F4F6F5] text-[#19324D]"
              }`}
            >
              {m.label}
            </button>
          ))}
          <button
            type="button"
            onClick={() => api.downloadCsvReport("/api/budget/report", "dhanadisha_budget_report.csv")}
            className="px-3.5 py-2 rounded-xl bg-[#FFF9EF] border border-[#E9A23B] text-[#19324D] text-xs font-bold flex items-center gap-1.5"
          >
            <Download className="w-4 h-4" />
            <span>{t("common.downloadReport")}</span>
          </button>
        </div>
      </div>

      {/* Summary KPIs */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-3.5">
        <div className="card-surface bg-white p-4 rounded-2xl border">
          <div className="text-xs text-gray-500 font-bold">Total Income</div>
          <div className="text-xl font-extrabold text-[#145A43]">₹{s.total_income.toLocaleString("en-IN")}</div>
          <div className="text-[11px] text-gray-500">Ag: ₹{s.agricultural_income.toLocaleString("en-IN")} | Other: ₹{s.non_agricultural_income.toLocaleString("en-IN")}</div>
        </div>
        <div className="card-surface bg-white p-4 rounded-2xl border">
          <div className="text-xs text-gray-500 font-bold">Total Expenses</div>
          <div className="text-xl font-extrabold text-[#19324D]">₹{s.total_expenses.toLocaleString("en-IN")}</div>
          <div className="text-[11px] text-gray-500">Home: ₹{s.household_expenses.toLocaleString("en-IN")} | Farm: ₹{s.agricultural_expenses.toLocaleString("en-IN")}</div>
        </div>
        <div className="card-surface bg-white p-4 rounded-2xl border">
          <div className="text-xs text-gray-500 font-bold">Remaining Balance</div>
          <div className={`text-xl font-extrabold ${s.remaining_balance >= 0 ? "text-[#218C68]" : "text-red-600"}`}>
            ₹{s.remaining_balance.toLocaleString("en-IN")}
          </div>
          <div className="text-[11px] text-gray-500">Loan EMIs: ₹{s.loan_obligations.toLocaleString("en-IN")}</div>
        </div>
        <div className="card-surface bg-[#E9F5EF] p-4 rounded-2xl border border-[#218C68]/20">
          <div className="text-xs text-[#145A43] font-bold">Savings Rate</div>
          <div className="text-xl font-extrabold text-[#145A43]">{s.savings_percentage}%</div>
          <div className="text-[11px] text-[#145A43]">Suggested target: ₹{s.suggested_savings_target.toLocaleString("en-IN")}</div>
        </div>
        <div className="card-surface bg-[#FFF9EF] p-4 rounded-2xl border border-[#E9A23B]/40 col-span-2 lg:col-span-1">
          <div className="text-xs text-[#19324D] font-bold">Top Spending</div>
          {s.high_expenditure_categories[0] ? (
            <>
              <div className="text-base font-extrabold text-[#19324D]">{s.high_expenditure_categories[0].category}</div>
              <div className="text-[11px] text-gray-600">{s.high_expenditure_categories[0].share_percent}% of total spend</div>
            </>
          ) : (
            <div className="text-xs text-gray-500">No expenses logged</div>
          )}
        </div>
      </div>

      {/* Forms: Add Income & Add Expense */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <form onSubmit={handleSaveIncome} className="card-surface bg-white rounded-2xl p-5 border space-y-3">
          <h3 className="font-extrabold text-[#145A43]">{editingIncomeId ? "Edit Income Entry" : "Add Income (Agricultural / Non-Agricultural)"}</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <input
              type="text"
              placeholder="Title (e.g. Milk Sale, Paddy Crop)"
              value={incForm.title}
              onChange={(e) => setIncForm({ ...incForm, title: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
              required
            />
            <select
              value={incForm.income_group}
              onChange={(e) => {
                const g = e.target.value;
                setIncForm({ ...incForm, income_group: g, category: g === "agricultural" ? AG_INCOME_CATS[0] : NON_AG_INCOME_CATS[0] });
              }}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              <option value="agricultural">Agricultural Income</option>
              <option value="non_agricultural">Non-Agricultural Income</option>
            </select>
            <select
              value={incForm.category}
              onChange={(e) => setIncForm({ ...incForm, category: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              {incCats.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <input
              type="number"
              min="1"
              step="any"
              placeholder="Amount (₹)"
              value={incForm.amount}
              onChange={(e) => setIncForm({ ...incForm, amount: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
              required
            />
            <select
              value={incForm.budget_mode}
              onChange={(e) => setIncForm({ ...incForm, budget_mode: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              <option value="monthly">Monthly Budget</option>
              <option value="seasonal">Seasonal Harvest Budget</option>
            </select>
            <button type="submit" className="px-4 py-2 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center justify-center gap-1.5">
              <Plus className="w-4 h-4" />
              <span>{editingIncomeId ? "Update Income" : "Add Income"}</span>
            </button>
          </div>
        </form>

        <form onSubmit={handleSaveExpense} className="card-surface bg-white rounded-2xl p-5 border space-y-3">
          <h3 className="font-extrabold text-[#19324D]">{editingExpenseId ? "Edit Expense Entry" : "Add Expense (Household / Farm / Loan)"}</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <input
              type="text"
              placeholder="Title (e.g. Seeds, Groceries, EMI)"
              value={expForm.title}
              onChange={(e) => setExpForm({ ...expForm, title: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
              required
            />
            <select
              value={expForm.expense_group}
              onChange={(e) => {
                const g = e.target.value;
                const firstCat = g === "household" ? HOUSEHOLD_EXP_CATS[0] : g === "agricultural" ? AG_EXP_CATS[0] : LOAN_EXP_CATS[0];
                setExpForm({ ...expForm, expense_group: g, category: firstCat });
              }}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              <option value="household">Household Expenses</option>
              <option value="agricultural">Agricultural Expenses</option>
              <option value="loan">Loan Obligations</option>
            </select>
            <select
              value={expForm.category}
              onChange={(e) => setExpForm({ ...expForm, category: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              {expCats.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <input
              type="number"
              min="1"
              step="any"
              placeholder="Amount (₹)"
              value={expForm.amount}
              onChange={(e) => setExpForm({ ...expForm, amount: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
              required
            />
            <select
              value={expForm.budget_mode}
              onChange={(e) => setExpForm({ ...expForm, budget_mode: e.target.value })}
              className="px-3 py-2 rounded-xl border text-sm"
            >
              <option value="monthly">Monthly Budget</option>
              <option value="seasonal">Seasonal Agricultural</option>
            </select>
            <button type="submit" className="px-4 py-2 rounded-xl bg-[#218C68] text-white font-bold text-sm flex items-center justify-center gap-1.5">
              <Plus className="w-4 h-4" />
              <span>{editingExpenseId ? "Update Expense" : "Add Expense"}</span>
            </button>
          </div>
        </form>
      </div>

      {/* Charts: Monthly vs Seasonal & Spending Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h3 className="font-extrabold text-[#19324D] mb-3">Income vs Expenses (Monthly & Seasonal)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={compareChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                <Legend />
                <Bar dataKey="Income" fill="#218C68" radius={[6, 6, 0, 0]} />
                <Bar dataKey="Expenses" fill="#E9A23B" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h3 className="font-extrabold text-[#19324D] mb-3">Spending Distribution by Category</h3>
          {s.category_breakdown.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={s.category_breakdown} dataKey="amount" nameKey="category" cx="50%" cy="50%" outerRadius={85} label>
                    {s.category_breakdown.map((_, idx) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-gray-500 py-12 text-center">Add expenses to view spending distribution.</p>
          )}
        </div>
      </div>

      {/* Unique Feature: Seasonal Income & Waiting-Period Cashflow */}
      <div className="card-surface bg-white rounded-2xl p-5 border space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-extrabold text-lg text-[#145A43] flex items-center gap-2">
              <Sprout className="w-5 h-5 text-[#218C68]" />
              <span>Seasonal Income & Pre-Harvest Waiting Period Planner</span>
            </h3>
            <p className="text-xs text-gray-600">
              See how household and crop input costs behave during the waiting months before harvest money arrives.
            </p>
          </div>
          <div className="px-3.5 py-2 rounded-xl bg-[#FFF9EF] border border-[#E9A23B] text-xs font-bold text-[#19324D]">
            Recommended Waiting-Period Buffer: ₹{cf.recommended_waiting_period_buffer.toLocaleString("en-IN")}
          </div>
        </div>

        <form onSubmit={handleSaveCrop} className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5 bg-[#F4F6F5] p-3.5 rounded-xl">
          <select value={cropForm.season} onChange={(e) => setCropForm({ ...cropForm, season: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs">
            <option value="Kharif">Kharif</option>
            <option value="Rabi">Rabi</option>
            <option value="Zaid">Zaid</option>
          </select>
          <input type="text" placeholder="Crop (e.g. Paddy)" value={cropForm.crop_name} onChange={(e) => setCropForm({ ...cropForm, crop_name: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs" required />
          <input type="number" min="1" max="12" placeholder="Sow Month (1-12)" value={cropForm.sowing_month} onChange={(e) => setCropForm({ ...cropForm, sowing_month: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs" title="Sowing Month (1-12)" />
          <input type="number" min="1" max="12" placeholder="Harvest Month" value={cropForm.harvest_month} onChange={(e) => setCropForm({ ...cropForm, harvest_month: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs" title="Harvest Month (1-12)" />
          <input type="number" min="0" placeholder="Pre-Harvest Cost ₹" value={cropForm.pre_harvest_cost} onChange={(e) => setCropForm({ ...cropForm, pre_harvest_cost: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs" />
          <input type="number" min="0" placeholder="Harvest Income ₹" value={cropForm.expected_harvest_income} onChange={(e) => setCropForm({ ...cropForm, expected_harvest_income: e.target.value })} className="px-2.5 py-2 rounded-lg border bg-white text-xs" />
          <button type="submit" className="px-3 py-2 rounded-lg bg-[#145A43] text-white text-xs font-bold">Add Crop Cycle</button>
        </form>

        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={cf.monthly_timeline}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
              <Legend />
              <Bar dataKey="inflow" name="Monthly Inflow" fill="#218C68" />
              <Bar dataKey="outflow" name="Monthly Outflow" fill="#E9A23B" />
              <Bar dataKey="projected_balance" name="Projected Cash Balance" fill="#19324D" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {cf.deficit_months.length > 0 && (
          <div className="p-3 rounded-xl bg-orange-50 border border-[#E9A23B] text-xs font-bold text-[#19324D]">
            Tight Cashflow Alert during waiting months: {cf.deficit_months.join(", ")}. Plan dairy/wage bridge income or emergency buffer beforehand.
          </div>
        )}
      </div>

      {/* Entry Tables */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h4 className="font-bold text-[#145A43] mb-3">Saved Income Entries ({data.incomes.length})</h4>
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {data.incomes.map((i) => (
              <div key={i.id} className="flex items-center justify-between p-2.5 rounded-xl bg-[#F4F6F5] text-xs">
                <div>
                  <div className="font-bold text-[#19324D]">{i.title}</div>
                  <div className="text-gray-500">{i.category} • {i.budget_mode}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-[#145A43]">₹{Number(i.amount).toLocaleString("en-IN")}</span>
                  <button type="button" onClick={() => { setEditingIncomeId(i.id); setIncForm({ ...i }); }} className="p-1 text-gray-500 hover:text-[#145A43]"><Edit3 className="w-3.5 h-3.5" /></button>
                  <button type="button" onClick={async () => { await api.deleteIncome(i.id); load(); }} className="p-1 text-gray-500 hover:text-red-600"><Trash2 className="w-3.5 h-3.5" /></button>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h4 className="font-bold text-[#19324D] mb-3">Saved Expense Entries ({data.expenses.length})</h4>
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {data.expenses.map((e) => (
              <div key={e.id} className="flex items-center justify-between p-2.5 rounded-xl bg-[#F4F6F5] text-xs">
                <div>
                  <div className="font-bold text-[#19324D]">{e.title}</div>
                  <div className="text-gray-500">{e.category} • {e.expense_group} • {e.budget_mode}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-[#19324D]">₹{Number(e.amount).toLocaleString("en-IN")}</span>
                  <button type="button" onClick={() => { setEditingExpenseId(e.id); setExpForm({ ...e }); }} className="p-1 text-gray-500 hover:text-[#145A43]"><Edit3 className="w-3.5 h-3.5" /></button>
                  <button type="button" onClick={async () => { await api.deleteExpense(e.id); load(); }} className="p-1 text-gray-500 hover:text-red-600"><Trash2 className="w-3.5 h-3.5" /></button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
