import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowUpRight,
  Award,
  Bell,
  BookOpen,
  Calculator,
  Landmark,
  Lightbulb,
  MessageCircle,
  PiggyBank,
  Scale,
  ShieldAlert,
  Sparkles,
  Wallet,
  Zap,
} from "lucide-react";
import AudioPlayer from "../components/AudioPlayer";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";
import { getLanguageMeta } from "../translations";

const QUICK_ACTIONS = [
  { id: "learn", label: "Learn Finance", icon: BookOpen, color: "bg-[#E9F5EF] text-[#145A43]" },
  { id: "budget", label: "Smart Budget", icon: Calculator, color: "bg-[#FFF9EF] text-[#19324D]" },
  { id: "savings", label: "Savings Planner", icon: PiggyBank, color: "bg-[#E9F5EF] text-[#145A43]" },
  { id: "schemes", label: "Banking & Schemes", icon: Landmark, color: "bg-[#FFF9EF] text-[#19324D]" },
  { id: "loanlens", label: "LoanLens", icon: Scale, color: "bg-[#E9F5EF] text-[#145A43]" },
  { id: "futureshock", label: "FutureShock", icon: Zap, color: "bg-[#FFF9EF] text-[#19324D]" },
  { id: "fraudshield", label: "FraudShield", icon: ShieldAlert, color: "bg-orange-50 text-[#19324D]" },
  { id: "saathi", label: "Voice Saathi", icon: MessageCircle, color: "bg-[#E9F5EF] text-[#145A43]" },
];

export default function HomeDashboard() {
  const { setActiveTab, languageCode, t, demoMode, toggleDemoMode } = useApp();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getDashboard()
      .then((res) => {
        if (active) setData(res);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [demoMode]);

  if (loading || !data) {
    return (
      <div className="p-8 text-center text-[#145A43] font-bold">
        {t("common.loading")}
      </div>
    );
  }

  const { profile, financial_overview: ov, health_score: hs, learning_progress: lp, daily_tip: tip, notifications } = data;
  const langMeta = getLanguageMeta(languageCode);
  const tipText = languageCode === "kn" ? tip.kn : tip.en;

  return (
    <div className="space-y-6">
      {/* A. Welcome Banner */}
      <section className="card-surface rounded-3xl bg-gradient-to-r from-[#145A43] to-[#218C68] text-white p-6 shadow-md flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 text-xs font-bold bg-white/15 px-3 py-1 rounded-full mb-2">
            <span>{t("dashboard.selectedLanguage")}: {langMeta.nativeName}</span>
            <span>•</span>
            <span>{t("common.level")}: {profile.learning_level}</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold">
            {t("dashboard.welcome")}, {profile.display_name}!
          </h2>
          <p className="text-sm text-[#E9F5EF] mt-1">
            {profile.household_profile.household_name} • {profile.household_profile.state} • {profile.background}
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          {!demoMode && (
            <button
              type="button"
              onClick={() => toggleDemoMode(true)}
              className="px-4 py-2.5 rounded-xl bg-[#FFF9EF] text-[#19324D] text-xs font-bold flex items-center gap-1.5 shadow-sm"
            >
              <Sparkles className="w-4 h-4 text-[#E9A23B]" />
              <span>{t("common.demoMode")}</span>
            </button>
          )}
          <button
            type="button"
            onClick={() => setActiveTab("profile")}
            className="px-4 py-2.5 rounded-xl bg-white/15 hover:bg-white/25 text-white text-xs font-bold"
          >
            Run Financial Health Check
          </button>
        </div>
      </section>

      {/* B. Financial Health Overview */}
      <section>
        <h3 className="text-lg font-extrabold text-[#19324D] mb-3">{t("dashboard.financialOverview")}</h3>
        <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            { label: t("dashboard.householdIncome"), value: `₹${Number(ov.household_income).toLocaleString("en-IN")}`, sub: "Est. monthly incl. farm share" },
            { label: t("dashboard.totalExpenses"), value: `₹${Number(ov.total_expenses).toLocaleString("en-IN")}`, sub: "Home + farm + EMI share" },
            { label: t("dashboard.availableBalance"), value: `₹${Number(ov.available_balance).toLocaleString("en-IN")}`, sub: ov.available_balance >= 0 ? "Monthly surplus" : "Deficit — check Smart Budget" },
            { label: t("dashboard.currentSavings"), value: `₹${Number(ov.current_savings).toLocaleString("en-IN")}`, sub: "Savings & goal balances" },
            { label: t("dashboard.outstandingLoans"), value: `₹${Number(ov.outstanding_loan_amount).toLocaleString("en-IN")}`, sub: "Recorded loan principal" },
            { label: t("dashboard.emergencyStatus"), value: ov.emergency_savings_status, sub: `Buffer: ₹${Number(ov.emergency_fund_amount).toLocaleString("en-IN")}` },
          ].map((card, i) => (
            <div key={i} className="card-surface bg-white rounded-2xl p-4 shadow-sm border border-gray-100">
              <div className="text-xs font-semibold text-gray-500">{card.label}</div>
              <div className="text-xl sm:text-2xl font-extrabold text-[#145A43] mt-1">{card.value}</div>
              <div className="text-xs text-gray-500 mt-1">{card.sub}</div>
            </div>
          ))}
        </div>
      </section>

      {/* C. Financial Health Score + E. Learning Progress */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 card-surface bg-white rounded-2xl p-5 shadow-sm border border-[#E9F5EF]">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
            <div>
              <h3 className="text-lg font-extrabold text-[#19324D]">{t("dashboard.healthScoreTitle")}</h3>
              <p className="text-xs text-gray-500">{hs.explanation}</p>
            </div>
            <div className="flex items-center gap-3">
              <div className="text-3xl font-extrabold text-[#145A43]">{hs.overall_score}/100</div>
              <span
                className={`px-3 py-1 rounded-full text-xs font-bold ${
                  hs.overall_score >= 70
                    ? "bg-[#E9F5EF] text-[#145A43]"
                    : hs.overall_score >= 45
                    ? "bg-[#FFF9EF] text-[#19324D] border border-[#E9A23B]"
                    : "bg-orange-100 text-orange-900"
                }`}
              >
                {hs.overall_status}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-4">
            {Object.entries(hs.component_scores).map(([key, val]) => (
              <div key={key} className="bg-[#F4F6F5] p-3 rounded-xl">
                <div className="flex justify-between text-xs font-bold text-[#19324D] mb-1">
                  <span className="capitalize">{key.replace(/_/g, " ")}</span>
                  <span>{val.score} / {val.max}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-[#218C68] h-2 rounded-full"
                    style={{ width: `${(val.score / val.max) * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>

          <div className="bg-[#FFF9EF] border border-[#E9A23B]/40 rounded-xl p-3 text-xs text-[#19324D] flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-[#E9A23B] shrink-0 mt-0.5" />
            <span>{t("dashboard.healthDisclaimer")}</span>
          </div>
        </div>

        {/* Learning Progress */}
        <div className="card-surface bg-white rounded-2xl p-5 shadow-sm border border-[#E9F5EF] flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Award className="w-5 h-5 text-[#218C68]" />
              <h3 className="text-lg font-extrabold text-[#19324D]">{t("dashboard.learningProgress")}</h3>
            </div>
            <div className="space-y-3">
              <div className="flex justify-between items-center p-3 rounded-xl bg-[#E9F5EF]">
                <span className="text-xs font-bold text-[#145A43]">{t("dashboard.completedLessons")}</span>
                <span className="text-lg font-extrabold text-[#145A43]">
                  {lp.completed_lessons} / {lp.total_lessons}
                </span>
              </div>
              <div className="flex justify-between items-center p-3 rounded-xl bg-[#F4F6F5]">
                <span className="text-xs font-bold text-[#19324D]">{t("dashboard.pendingLessons")}</span>
                <span className="text-lg font-extrabold text-[#19324D]">{lp.pending_lessons}</span>
              </div>
              <div className="flex justify-between items-center p-3 rounded-xl bg-[#FFF9EF]">
                <span className="text-xs font-bold text-[#19324D]">{t("dashboard.quizScore")}</span>
                <span className="text-lg font-extrabold text-[#145A43]">{lp.average_quiz_score}%</span>
              </div>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setActiveTab("progress")}
            className="mt-4 w-full py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm hover:bg-[#218C68]"
          >
            Open My Progress & Assessments
          </button>
        </div>
      </section>

      {/* D. Quick Actions */}
      <section>
        <h3 className="text-lg font-extrabold text-[#19324D] mb-3">{t("dashboard.quickActions")}</h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
          {QUICK_ACTIONS.map((qa) => {
            const Icon = qa.icon;
            return (
              <button
                key={qa.id}
                type="button"
                onClick={() => setActiveTab(qa.id)}
                className={`card-surface ${qa.color} p-4 rounded-2xl border border-gray-200/70 shadow-sm hover:shadow-md transition text-left flex items-center justify-between`}
              >
                <div className="flex items-center gap-3">
                  <div className="p-2.5 rounded-xl bg-white shadow-sm">
                    <Icon className="w-5 h-5 text-[#145A43]" />
                  </div>
                  <span className="font-bold text-sm">{qa.label}</span>
                </div>
                <ArrowUpRight className="w-4 h-4 opacity-60 shrink-0" />
              </button>
            );
          })}
        </div>
      </section>

      {/* F. Daily Financial Tip & G. Notifications */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-[#FFF9EF] rounded-2xl p-5 border border-[#E9A23B]/40 shadow-sm">
          <div className="flex items-center justify-between gap-2 mb-3">
            <div className="flex items-center gap-2">
              <Lightbulb className="w-5 h-5 text-[#E9A23B]" />
              <h3 className="text-base font-extrabold text-[#19324D]">{t("dashboard.dailyTip")}</h3>
            </div>
            <AudioPlayer text={tipText} />
          </div>
          <p className="text-sm sm:text-base font-medium text-[#19324D] leading-relaxed">{tipText}</p>
        </div>

        <div className="card-surface bg-white rounded-2xl p-5 border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <Bell className="w-5 h-5 text-[#218C68]" />
              <h3 className="text-base font-extrabold text-[#19324D]">{t("dashboard.notifications")}</h3>
            </div>
            <button
              type="button"
              onClick={() => setActiveTab("profile")}
              className="text-xs font-bold text-[#218C68] hover:underline"
            >
              Manage Calendar
            </button>
          </div>
          <div className="space-y-2.5">
            {notifications.map((n) => (
              <div
                key={n.id}
                className={`p-3 rounded-xl text-xs sm:text-sm flex items-start justify-between gap-2 ${
                  n.category === "fraud_alert"
                    ? "bg-orange-50 border border-[#E9A23B]/50 text-[#19324D]"
                    : "bg-[#F4F6F5] text-[#19324D]"
                }`}
              >
                <div className="font-medium">{n.title}</div>
                <span className="text-[11px] font-bold text-gray-500 shrink-0">{n.due_date}</span>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
