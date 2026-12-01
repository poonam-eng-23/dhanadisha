import React, { useEffect, useState } from "react";
import { Calendar, CheckCircle2, Circle, Plus, Trash2 } from "lucide-react";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

const CATEGORIES = [
  { value: "seasonal_income", label: "Seasonal Income" },
  { value: "farming_expense", label: "Expected Farming Expense" },
  { value: "loan_repayment", label: "Loan Repayment Date" },
  { value: "savings_target", label: "Savings Target" },
  { value: "learning", label: "Learning Reminder" },
];

export default function FinancialCalendarPanel() {
  const { showToast } = useApp();
  const [reminders, setReminders] = useState([]);
  const [form, setForm] = useState({
    title: "",
    category: "farming_expense",
    due_date: new Date().toISOString().slice(0, 10),
    amount: "",
    notes: "",
  });

  const load = async () => {
    try {
      const data = await api.getCalendar();
      setReminders(data.reminders || []);
    } catch {}
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!form.title.trim()) {
      showToast("Please enter a reminder title.", "error");
      return;
    }
    try {
      await api.createReminder({
        ...form,
        amount: form.amount ? Number(form.amount) : 0,
      });
      setForm({ ...form, title: "", amount: "", notes: "" });
      showToast("Financial calendar reminder saved");
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const toggle = async (id) => {
    await api.toggleReminder(id);
    load();
  };

  const remove = async (id) => {
    await api.deleteReminder(id);
    load();
  };

  return (
    <div className="card-surface bg-white rounded-2xl p-5 shadow-sm border border-[#E9F5EF]">
      <div className="flex items-center gap-2 mb-4">
        <Calendar className="w-5 h-5 text-[#218C68]" />
        <h3 className="text-lg font-bold text-[#19324D]">Financial Calendar & Reminders</h3>
      </div>

      <form onSubmit={handleAdd} className="grid grid-cols-1 md:grid-cols-5 gap-3 mb-5 bg-[#F4F6F5] p-3.5 rounded-xl">
        <input
          type="text"
          placeholder="Event (e.g. Paddy Seed Purchase)"
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          className="md:col-span-2 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
          required
        />
        <select
          value={form.category}
          onChange={(e) => setForm({ ...form, category: e.target.value })}
          className="px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
        >
          {CATEGORIES.map((c) => (
            <option key={c.value} value={c.value}>{c.label}</option>
          ))}
        </select>
        <input
          type="date"
          value={form.due_date}
          onChange={(e) => setForm({ ...form, due_date: e.target.value })}
          className="px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
          required
        />
        <div className="flex gap-2">
          <input
            type="number"
            min="0"
            placeholder="₹ Amount"
            value={form.amount}
            onChange={(e) => setForm({ ...form, amount: e.target.value })}
            className="w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
          />
          <button
            type="submit"
            className="px-3.5 py-2 bg-[#145A43] text-white rounded-lg font-semibold text-sm flex items-center gap-1 hover:bg-[#218C68]"
          >
            <Plus className="w-4 h-4" />
          </button>
        </div>
      </form>

      <div className="space-y-2.5 max-h-72 overflow-y-auto">
        {reminders.length === 0 ? (
          <p className="text-sm text-gray-500">No upcoming financial calendar items yet.</p>
        ) : (
          reminders.map((r) => (
            <div
              key={r.id}
              className={`flex items-center justify-between p-3 rounded-xl border ${
                r.is_completed ? "bg-gray-50 border-gray-200 opacity-70" : "bg-[#FFF9EF] border-[#E9A23B]/30"
              }`}
            >
              <button type="button" onClick={() => toggle(r.id)} className="flex items-center gap-3 text-left flex-1">
                {r.is_completed ? (
                  <CheckCircle2 className="w-5 h-5 text-[#218C68] shrink-0" />
                ) : (
                  <Circle className="w-5 h-5 text-[#E9A23B] shrink-0" />
                )}
                <div>
                  <div className={`font-semibold text-sm ${r.is_completed ? "line-through text-gray-500" : "text-[#19324D]"}`}>
                    {r.title}
                  </div>
                  <div className="text-xs text-gray-600">
                    {r.due_date} • {r.category.replace("_", " ")} {r.amount > 0 ? `• ₹${Number(r.amount).toLocaleString("en-IN")}` : ""}
                  </div>
                </div>
              </button>
              <button
                type="button"
                onClick={() => remove(r.id)}
                className="p-1.5 text-gray-400 hover:text-red-600"
                aria-label="Delete reminder"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
