import React, { useState } from "react";
import { ArrowRight, Check, Headphones, Sparkles, Volume2, BookOpen } from "lucide-react";
import DhanadishaLogo from "../assets/DhanadishaLogo";
import { useApp } from "../context/AppContext";
import { api, getStoredClientToken } from "../services/api";
import { SUPPORTED_LANGUAGES } from "../translations";

const BACKGROUNDS = [
  "Farmer",
  "Agricultural labourer",
  "Rural household member",
  "Small business owner",
  "Student",
  "Other",
];

const EDUCATIONS = [
  "No formal education",
  "Primary education",
  "Secondary education",
  "Higher secondary",
  "Graduate",
  "Postgraduate",
];

const AWARENESS_LEVELS = [
  "I am completely new to financial concepts.",
  "I know a few financial concepts.",
  "I understand banking, savings and loans.",
  "I have good financial knowledge.",
];

export default function Onboarding({ onComplete }) {
  const { languageCode, updatePreferences, toggleDemoMode, loadProfile, showToast, t } = useApp();
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    display_name: "",
    language_code: languageCode || "en",
    learning_preference: "Both",
    background: "Farmer",
    education_level: "Secondary education",
    financial_awareness: "I know a few financial concepts.",
    household_name: "My Family Household",
    state: "Karnataka",
    household_members: 4,
    monthly_household_income: "",
    seasonal_agricultural_income: "",
    farming_expenses: "",
    household_expenses: "",
    existing_loans: "",
    current_savings: "",
    emergency_savings_available: false,
    emergency_fund_amount: "",
  });

  const handleLanguagePick = (code) => {
    setForm((prev) => ({ ...prev, language_code: code }));
    updatePreferences({ language_code: code });
  };

  const finishOnboarding = async (skipSensitive = false) => {
    setSubmitting(true);
    try {
      await api.completeOnboarding({
        client_token: getStoredClientToken(),
        display_name: form.display_name.trim() || "Guest Farmer",
        language_code: form.language_code,
        learning_preference: form.learning_preference,
        background: form.background,
        education_level: form.education_level,
        financial_awareness: form.financial_awareness,
        household_name: form.household_name || "My Family Household",
        state: form.state || "Karnataka",
        household_members: Number(form.household_members) || 4,
        monthly_household_income: skipSensitive ? 0 : Number(form.monthly_household_income || 0),
        seasonal_agricultural_income: skipSensitive ? 0 : Number(form.seasonal_agricultural_income || 0),
        farming_expenses: skipSensitive ? 0 : Number(form.farming_expenses || 0),
        household_expenses: skipSensitive ? 0 : Number(form.household_expenses || 0),
        existing_loans: skipSensitive ? 0 : Number(form.existing_loans || 0),
        current_savings: skipSensitive ? 0 : Number(form.current_savings || 0),
        emergency_savings_available: skipSensitive ? false : Boolean(form.emergency_savings_available),
        emergency_fund_amount: skipSensitive ? 0 : Number(form.emergency_fund_amount || 0),
        skipped_sensitive: skipSensitive,
      });
      await loadProfile();
      showToast("Welcome to DHANADISHA! Your personalised dashboard is ready.");
      if (onComplete) onComplete();
    } catch (err) {
      showToast(err.message || "Could not save onboarding profile", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#FFF9EF] via-[#E9F5EF] to-[#F4F6F5] flex items-center justify-center p-4">
      <div className="max-w-3xl w-full bg-white rounded-3xl shadow-xl border border-[#218C68]/15 overflow-hidden">
        {/* Progress Header */}
        <div className="bg-[#145A43] text-white px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <DhanadishaLogo size={42} />
            <div>
              <h1 className="font-extrabold text-xl">DHANADISHA</h1>
              <p className="text-xs text-[#E9F5EF]">{t("tagline")}</p>
            </div>
          </div>
          <div className="text-xs font-bold bg-white/15 px-3 py-1.5 rounded-full">
            Step {step} of 7
          </div>
        </div>

        <div className="w-full bg-[#E9F5EF] h-2">
          <div
            className="bg-[#218C68] h-2 transition-all duration-300"
            style={{ width: `${(step / 7) * 100}%` }}
          />
        </div>

        <div className="p-6 sm:p-8">
          {/* Step 1: Welcome */}
          {step === 1 && (
            <div className="space-y-6 text-center">
              <div className="mx-auto w-20 h-20 rounded-full bg-[#E9F5EF] flex items-center justify-center">
                <DhanadishaLogo size={58} />
              </div>
              <div>
                <h2 className="text-2xl sm:text-3xl font-extrabold text-[#19324D]">
                  {t("onboarding.welcomeTitle")}
                </h2>
                <p className="mt-2 text-gray-600 max-w-xl mx-auto">
                  {t("onboarding.welcomeSubtitle")}
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-left">
                <div className="p-4 rounded-2xl bg-[#E9F5EF] border border-[#218C68]/20">
                  <div className="font-extrabold text-[#145A43]">1. {t("pillars.understand")}</div>
                  <p className="text-xs text-gray-700 mt-1">Simple audio & visual lessons in your language.</p>
                </div>
                <div className="p-4 rounded-2xl bg-[#FFF9EF] border border-[#E9A23B]/30">
                  <div className="font-extrabold text-[#19324D]">2. {t("pillars.practise")}</div>
                  <p className="text-xs text-gray-700 mt-1">Plan seasonal farm budgets, loans & FutureShock scenarios.</p>
                </div>
                <div className="p-4 rounded-2xl bg-[#E9F5EF] border border-[#218C68]/20">
                  <div className="font-extrabold text-[#145A43]">3. {t("pillars.improve")}</div>
                  <p className="text-xs text-gray-700 mt-1">Track literacy score, savings & fraud safety skills.</p>
                </div>
              </div>
              <div className="max-w-sm mx-auto text-left">
                <label className="block text-sm font-bold text-[#19324D] mb-1">Your Name / Nickname (Optional)</label>
                <input
                  type="text"
                  placeholder="e.g. Ramesh / Lakshmi"
                  value={form.display_name}
                  onChange={(e) => setForm({ ...form, display_name: e.target.value })}
                  className="w-full px-4 py-2.5 rounded-xl border border-gray-300 focus:ring-2 focus:ring-[#218C68]"
                />
              </div>
              <div className="flex flex-col sm:flex-row gap-3 justify-center pt-2">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="px-6 py-3.5 rounded-2xl bg-[#145A43] text-white font-bold flex items-center justify-center gap-2 hover:bg-[#218C68]"
                >
                  <span>{t("onboarding.startBtn")}</span>
                  <ArrowRight className="w-5 h-5" />
                </button>
                <button
                  type="button"
                  onClick={async () => {
                    await toggleDemoMode(true);
                    if (onComplete) onComplete();
                  }}
                  className="px-6 py-3.5 rounded-2xl bg-[#FFF9EF] border-2 border-[#E9A23B] text-[#19324D] font-bold flex items-center justify-center gap-2 hover:bg-[#E9A23B]/20"
                >
                  <Sparkles className="w-5 h-5 text-[#E9A23B]" />
                  <span>{t("onboarding.tryDemoBtn")}</span>
                </button>
              </div>
            </div>
          )}

          {/* Step 2: Language */}
          {step === 2 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepLang")}</h2>
              <p className="text-sm text-gray-600">
                Supports English & all 22 constitutionally scheduled Indian languages. English and Kannada (ಕನ್ನಡ) include full complete bilingual lessons & voice packs.
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5 max-h-80 overflow-y-auto pr-1">
                {SUPPORTED_LANGUAGES.map((lang) => {
                  const selected = form.language_code === lang.code;
                  return (
                    <button
                      key={lang.code}
                      type="button"
                      onClick={() => handleLanguagePick(lang.code)}
                      className={`p-3 rounded-xl border text-left transition ${
                        selected
                          ? "bg-[#145A43] text-white border-[#145A43] shadow-md"
                          : "bg-[#F4F6F5] text-[#19324D] border-gray-200 hover:bg-[#E9F5EF]"
                      }`}
                    >
                      <div className="font-bold text-sm">{lang.nativeName}</div>
                      <div className={`text-xs ${selected ? "text-[#E9F5EF]" : "text-gray-500"}`}>{lang.name}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Step 3: Learning Preference */}
          {step === 3 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepPref")}</h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {[
                  { id: "Text", label: "Text learning", icon: BookOpen, desc: "Read simple cards and examples" },
                  { id: "Audio", label: "Audio learning", icon: Volume2, desc: "Listen to lessons read aloud" },
                  { id: "Both", label: "Both", icon: Headphones, desc: "Read and listen together (Recommended)" },
                ].map((opt) => {
                  const Icon = opt.icon;
                  const active = form.learning_preference === opt.id;
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() => setForm({ ...form, learning_preference: opt.id })}
                      className={`p-5 rounded-2xl border-2 text-left transition ${
                        active ? "border-[#145A43] bg-[#E9F5EF]" : "border-gray-200 hover:border-[#218C68]"
                      }`}
                    >
                      <Icon className="w-8 h-8 text-[#145A43] mb-3" />
                      <div className="font-bold text-[#19324D]">{opt.label}</div>
                      <div className="text-xs text-gray-600 mt-1">{opt.desc}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Step 4: Background */}
          {step === 4 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepBackground")}</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {BACKGROUNDS.map((bg) => (
                  <button
                    key={bg}
                    type="button"
                    onClick={() => setForm({ ...form, background: bg })}
                    className={`p-4 rounded-xl border-2 text-left font-bold flex items-center justify-between ${
                      form.background === bg ? "border-[#145A43] bg-[#E9F5EF] text-[#145A43]" : "border-gray-200"
                    }`}
                  >
                    <span>{bg}</span>
                    {form.background === bg && <Check className="w-5 h-5" />}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 5: Education */}
          {step === 5 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepEducation")}</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {EDUCATIONS.map((edu) => (
                  <button
                    key={edu}
                    type="button"
                    onClick={() => setForm({ ...form, education_level: edu })}
                    className={`p-4 rounded-xl border-2 text-left font-bold flex items-center justify-between ${
                      form.education_level === edu ? "border-[#145A43] bg-[#E9F5EF] text-[#145A43]" : "border-gray-200"
                    }`}
                  >
                    <span>{edu}</span>
                    {form.education_level === edu && <Check className="w-5 h-5" />}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 6: Financial Awareness */}
          {step === 6 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepAwareness")}</h2>
              <div className="space-y-3">
                {AWARENESS_LEVELS.map((lvl) => (
                  <button
                    key={lvl}
                    type="button"
                    onClick={() => setForm({ ...form, financial_awareness: lvl })}
                    className={`w-full p-4 rounded-xl border-2 text-left font-semibold flex items-center justify-between ${
                      form.financial_awareness === lvl ? "border-[#145A43] bg-[#E9F5EF] text-[#145A43]" : "border-gray-200"
                    }`}
                  >
                    <span>{lvl}</span>
                    {form.financial_awareness === lvl && <Check className="w-5 h-5" />}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 7: Optional Household Financial Info */}
          {step === 7 && (
            <div className="space-y-4">
              <h2 className="text-xl font-extrabold text-[#19324D]">{t("onboarding.stepHousehold")}</h2>
              <p className="text-sm text-gray-600">{t("onboarding.stepHouseholdHint")}</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="text-xs font-bold text-gray-700">Household Members</label>
                  <input
                    type="number"
                    min="1"
                    value={form.household_members}
                    onChange={(e) => setForm({ ...form, household_members: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">State</label>
                  <input
                    type="text"
                    value={form.state}
                    onChange={(e) => setForm({ ...form, state: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Monthly Household Income (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.monthly_household_income}
                    onChange={(e) => setForm({ ...form, monthly_household_income: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Seasonal Agricultural Income (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.seasonal_agricultural_income}
                    onChange={(e) => setForm({ ...form, seasonal_agricultural_income: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Seasonal Farming Expenses (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.farming_expenses}
                    onChange={(e) => setForm({ ...form, farming_expenses: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Monthly Household Expenses (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.household_expenses}
                    onChange={(e) => setForm({ ...form, household_expenses: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Existing Loans Total (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.existing_loans}
                    onChange={(e) => setForm({ ...form, existing_loans: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
                <div>
                  <label className="text-xs font-bold text-gray-700">Current Savings (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Optional"
                    value={form.current_savings}
                    onChange={(e) => setForm({ ...form, current_savings: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
              </div>
              <label className="flex items-center gap-2 text-sm font-medium text-[#19324D] pt-1">
                <input
                  type="checkbox"
                  checked={form.emergency_savings_available}
                  onChange={(e) => setForm({ ...form, emergency_savings_available: e.target.checked })}
                  className="w-4 h-4 accent-[#145A43]"
                />
                <span>We have separate emergency savings available</span>
              </label>
              {form.emergency_savings_available && (
                <div>
                  <label className="text-xs font-bold text-gray-700">Emergency Fund Amount (₹)</label>
                  <input
                    type="number"
                    min="0"
                    value={form.emergency_fund_amount}
                    onChange={(e) => setForm({ ...form, emergency_fund_amount: e.target.value })}
                    className="w-full mt-1 px-3 py-2 rounded-xl border border-gray-300"
                  />
                </div>
              )}
            </div>
          )}

          {/* Footer Step Navigation */}
          {step > 1 && (
            <div className="mt-8 flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-gray-100">
              <button
                type="button"
                onClick={() => setStep(step - 1)}
                className="px-5 py-2.5 rounded-xl bg-[#F4F6F5] text-[#19324D] font-bold text-sm"
              >
                {t("common.back")}
              </button>

              <div className="flex flex-wrap gap-2.5">
                {step === 7 ? (
                  <>
                    <button
                      type="button"
                      disabled={submitting}
                      onClick={() => finishOnboarding(true)}
                      className="px-4 py-2.5 rounded-xl border border-gray-300 text-gray-700 font-bold text-sm hover:bg-gray-50"
                    >
                      {t("common.skip")}
                    </button>
                    <button
                      type="button"
                      disabled={submitting}
                      onClick={() => finishOnboarding(false)}
                      className="px-6 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm hover:bg-[#218C68]"
                    >
                      {submitting ? t("common.loading") : t("onboarding.finishBtn")}
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={() => setStep(step + 1)}
                    className="px-6 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center gap-2 hover:bg-[#218C68]"
                  >
                    <span>{t("common.next")}</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
