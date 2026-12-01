import React, { useEffect, useState } from "react";
import { PiggyBank, Plus, ShieldCheck, Sparkles, Trash2 } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

const GOAL_CATEGORIES = [
  "Purchase seeds",
  "Buy agricultural equipment",
  "Children's education",
  "Medical emergency fund",
  "Home improvement",
  "Livestock purchase",
  "Next farming season expenses",
  "General household savings",
];

export default function SavingsPlanner() {
  const { showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [depositInputs, setDepositInputs] = useState({});
  const [form, setForm] = useState({
    goal_name: "",
    category: "Purchase seeds",
    target_amount: "",
    current_saved_amount: "",
    target_date: "2027-06-01",
    saving_frequency: "monthly",
    is_emergency_fund: false,
  });

  const load = async () => {
    try {
      const res = await api.getSavings();
      setData(res);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!form.goal_name.trim() || Number(form.target_amount) <= 0) {
      showToast("Enter a goal name and positive target amount.", "error");
      return;
    }
    try {
      await api.createGoal({
        ...form,
        target_amount: Number(form.target_amount),
        current_saved_amount: Number(form.current_saved_amount || 0),
        is_emergency_fund: form.is_emergency_fund || form.category === "Medical emergency fund",
      });
      setForm({ ...form, goal_name: "", target_amount: "", current_saved_amount: "" });
      showToast("Savings goal created");
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleDeposit = async (goalId) => {
    const amt = Number(depositInputs[goalId]);
    if (!amt || amt <= 0) {
      showToast("Enter a positive amount to add.", "error");
      return;
    }
    try {
      await api.depositGoal(goalId, { amount: amt, note: "Saved deposit" });
      setDepositInputs({ ...depositInputs, [goalId]: "" });
      showToast(`Added ₹${amt.toLocaleString("en-IN")} to your goal!`);
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const ep = data.emergency_planner;

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF] flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.savingsTitle")}</h2>
          <p className="text-xs text-gray-600">Plan household and farming goals safely. No risky products or guaranteed-return claims.</p>
        </div>
        <div className="text-right">
          <div className="text-xs text-gray-500 font-bold">Total Saved Across Goals</div>
          <div className="text-2xl font-extrabold text-[#145A43]">₹{data.total_saved.toLocaleString("en-IN")}</div>
        </div>
      </div>

      {/* A. Emergency Fund Planner */}
      <div className="card-surface bg-gradient-to-r from-[#E9F5EF] to-[#FFF9EF] rounded-2xl p-5 border border-[#218C68]/30">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-[#145A43]" />
            <h3 className="font-extrabold text-[#145A43]">Emergency Fund Planner (3-Month Essential Buffer)</h3>
          </div>
          <span className="font-extrabold text-sm text-[#19324D]">
            ₹{ep.current_emergency_saved.toLocaleString("en-IN")} / ₹{ep.recommended_3_month_target.toLocaleString("en-IN")} ({ep.coverage_percent}%)
          </span>
        </div>
        <div className="w-full bg-white rounded-full h-3 overflow-hidden border border-[#218C68]/20">
          <div className="bg-[#218C68] h-3 rounded-full transition-all" style={{ width: `${ep.coverage_percent}%` }} />
        </div>
        <p className="text-xs text-gray-700 mt-2">
          Keeping an emergency reserve prevents forced high-interest borrowing during illness, pump failure, or delayed rains.
        </p>
      </div>

      {/* Create New Goal */}
      <form onSubmit={handleCreate} className="card-surface bg-white rounded-2xl p-5 border space-y-3">
        <h3 className="font-extrabold text-[#19324D] flex items-center gap-2">
          <PiggyBank className="w-5 h-5 text-[#218C68]" />
          <span>Create Savings Goal</span>
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
          <input
            type="text"
            placeholder="Goal name (e.g. Drip Pipe)"
            value={form.goal_name}
            onChange={(e) => setForm({ ...form, goal_name: e.target.value })}
            className="lg:col-span-2 px-3 py-2 rounded-xl border text-sm"
            required
          />
          <select
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            className="px-3 py-2 rounded-xl border text-sm"
          >
            {GOAL_CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <input
            type="number"
            min="1"
            placeholder="Target ₹"
            value={form.target_amount}
            onChange={(e) => setForm({ ...form, target_amount: e.target.value })}
            className="px-3 py-2 rounded-xl border text-sm"
            required
          />
          <input
            type="number"
            min="0"
            placeholder="Saved so far ₹"
            value={form.current_saved_amount}
            onChange={(e) => setForm({ ...form, current_saved_amount: e.target.value })}
            className="px-3 py-2 rounded-xl border text-sm"
          />
          <input
            type="date"
            value={form.target_date}
            onChange={(e) => setForm({ ...form, target_date: e.target.value })}
            className="px-3 py-2 rounded-xl border text-sm"
            required
          />
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-4">
            <select
              value={form.saving_frequency}
              onChange={(e) => setForm({ ...form, saving_frequency: e.target.value })}
              className="px-3 py-2 rounded-xl border text-xs font-bold"
            >
              <option value="monthly">Monthly saving plan</option>
              <option value="weekly">Weekly saving plan</option>
            </select>
            <label className="flex items-center gap-2 text-xs font-bold text-[#19324D]">
              <input
                type="checkbox"
                checked={form.is_emergency_fund}
                onChange={(e) => setForm({ ...form, is_emergency_fund: e.target.checked })}
                className="accent-[#145A43]"
              />
              <span>Mark as Emergency Fund</span>
            </label>
          </div>
          <button type="submit" className="px-5 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center gap-1.5">
            <Plus className="w-4 h-4" />
            <span>Add Goal</span>
          </button>
        </div>
      </form>

      {/* Multiple Goals Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data.goals.map((g) => (
          <div key={g.id} className="card-surface bg-white rounded-2xl p-5 border space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-[#E9F5EF] text-[#145A43]">
                  {g.category}
                </span>
                <h4 className="font-extrabold text-lg text-[#19324D] mt-1">{g.goal_name}</h4>
              </div>
              <button
                type="button"
                onClick={async () => { await api.deleteGoal(g.id); load(); }}
                className="p-1.5 text-gray-400 hover:text-red-600"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>

            <div>
              <div className="flex justify-between text-xs font-bold mb-1">
                <span className="text-[#145A43]">Saved: ₹{g.current_saved_amount.toLocaleString("en-IN")}</span>
                <span className="text-gray-600">Target: ₹{g.target_amount.toLocaleString("en-IN")} ({g.progress_percentage}%)</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div className="bg-[#218C68] h-3 rounded-full" style={{ width: `${g.progress_percentage}%` }} />
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 text-xs bg-[#F4F6F5] p-3 rounded-xl">
              <div>
                <div className="text-gray-500">Remaining</div>
                <div className="font-bold text-[#19324D]">₹{g.remaining_amount.toLocaleString("en-IN")}</div>
              </div>
              <div>
                <div className="text-gray-500">Need / Month</div>
                <div className="font-bold text-[#145A43]">₹{g.required_monthly_savings.toLocaleString("en-IN")}</div>
              </div>
              <div>
                <div className="text-gray-500">Need / Week</div>
                <div className="font-bold text-[#145A43]">₹{g.required_weekly_savings.toLocaleString("en-IN")}</div>
              </div>
            </div>

            <div className="text-xs text-gray-500">Target / Est. Completion: <strong>{g.estimated_completion_date}</strong></div>

            <div className="flex gap-2 pt-1">
              <input
                type="number"
                min="1"
                placeholder="Add ₹ saved today"
                value={depositInputs[g.id] || ""}
                onChange={(e) => setDepositInputs({ ...depositInputs, [g.id]: e.target.value })}
                className="flex-1 px-3 py-2 rounded-xl border text-sm"
              />
              <button
                type="button"
                onClick={() => handleDeposit(g.id)}
                className="px-4 py-2 rounded-xl bg-[#218C68] text-white font-bold text-xs"
              >
                + Deposit
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* C. Progress Tracker Chart + B. Habit Builder */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h3 className="font-extrabold text-[#19324D] mb-3">Savings Progress by Goal</h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.goals}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="goal_name" />
                <YAxis />
                <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                <Bar dataKey="current_saved_amount" name="Saved ₹" fill="#218C68" />
                <Bar dataKey="remaining_amount" name="Remaining ₹" fill="#E9A23B" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card-surface bg-white rounded-2xl p-5 border space-y-3">
          <h3 className="font-extrabold text-[#19324D] flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-[#E9A23B]" />
            <span>Savings Habit Builder</span>
          </h3>
          {data.habit_activities.map((h, i) => (
            <div key={i} className="p-3.5 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/30">
              <div className="flex justify-between font-bold text-sm text-[#19324D]">
                <span>{h.title}</span>
                <span className="text-[#145A43]">{h.amount_tip}</span>
              </div>
              <p className="text-xs text-gray-700 mt-1">{h.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
