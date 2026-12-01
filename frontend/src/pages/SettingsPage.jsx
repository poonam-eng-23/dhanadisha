import React, { useState } from "react";
import { Eye, Globe, Lock, ShieldCheck, Trash2, Type, Volume2 } from "lucide-react";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";
import { SUPPORTED_LANGUAGES } from "../translations";

export default function SettingsPage() {
  const {
    languageCode,
    textSize,
    highContrast,
    explanationMode,
    audioEnabled,
    updatePreferences,
    loadProfile,
    showToast,
    t,
    demoMode,
  } = useApp();
  const [confirmDelete, setConfirmDelete] = useState(false);

  const handleDeleteAll = async () => {
    try {
      const res = await api.deleteProfile();
      if (res.deleted) {
        localStorage.removeItem("dhanadisha_client_token");
        showToast("Your saved household data has been permanently deleted.");
        setConfirmDelete(false);
        await loadProfile();
      } else {
        showToast(res.message, "error");
      }
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF]">
        <h2 className="text-xl font-extrabold text-[#19324D] mb-1">{t("modules.settingsTitle")}</h2>
        <p className="text-sm text-gray-600 mb-5">
          Customise language across 23 Indian languages, readability, audio playback, and privacy controls.
        </p>

        {/* Language Picker */}
        <div className="mb-6">
          <div className="flex items-center gap-2 font-bold text-[#145A43] mb-2">
            <Globe className="w-5 h-5" />
            <span>Preferred Language (22 Scheduled Indian Languages + English)</span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2.5">
            {SUPPORTED_LANGUAGES.map((lang) => (
              <button
                key={lang.code}
                type="button"
                onClick={() => updatePreferences({ language_code: lang.code })}
                className={`p-3 rounded-xl border text-left transition ${
                  languageCode === lang.code
                    ? "bg-[#145A43] text-white border-[#145A43]"
                    : "bg-[#F4F6F5] text-[#19324D] border-gray-200 hover:bg-[#E9F5EF]"
                }`}
              >
                <div className="font-bold text-sm">{lang.nativeName}</div>
                <div className={`text-[11px] ${languageCode === lang.code ? "text-[#E9F5EF]" : "text-gray-500"}`}>
                  {lang.name} • {lang.script}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Accessibility Controls */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4 border-t border-gray-100">
          <div className="p-4 rounded-xl bg-[#F4F6F5]">
            <div className="flex items-center gap-2 font-bold text-sm text-[#19324D] mb-2">
              <Type className="w-4 h-4 text-[#218C68]" />
              <span>Adjustable Text Size</span>
            </div>
            <div className="flex gap-2">
              {["small", "medium", "large"].map((sz) => (
                <button
                  key={sz}
                  type="button"
                  onClick={() => updatePreferences({ text_size: sz })}
                  className={`flex-1 py-2 rounded-lg text-xs font-bold capitalize ${
                    textSize === sz ? "bg-[#145A43] text-white" : "bg-white text-[#19324D] border"
                  }`}
                >
                  {sz}
                </button>
              ))}
            </div>
          </div>

          <div className="p-4 rounded-xl bg-[#F4F6F5]">
            <div className="flex items-center gap-2 font-bold text-sm text-[#19324D] mb-2">
              <Eye className="w-4 h-4 text-[#218C68]" />
              <span>High-Contrast Mode & Explanation Depth</span>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => updatePreferences({ high_contrast: !highContrast })}
                className={`px-3.5 py-2 rounded-lg text-xs font-bold ${
                  highContrast ? "bg-[#19324D] text-white" : "bg-white text-[#19324D] border"
                }`}
              >
                High Contrast: {highContrast ? "ON" : "OFF"}
              </button>
              <button
                type="button"
                onClick={() =>
                  updatePreferences({ explanation_mode: explanationMode === "simple" ? "advanced" : "simple" })
                }
                className="px-3.5 py-2 rounded-lg text-xs font-bold bg-white text-[#19324D] border"
              >
                Mode: {explanationMode === "simple" ? "Simple Words" : "Detailed / Advanced"}
              </button>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-[#F4F6F5] md:col-span-2 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Volume2 className="w-5 h-5 text-[#145A43]" />
              <div>
                <div className="font-bold text-sm text-[#19324D]">Audio Learning (Text-to-Speech)</div>
                <div className="text-xs text-gray-600">Play audio explanations on lessons, tips, and Voice Saathi answers.</div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => updatePreferences({ audio_enabled: !audioEnabled })}
              className={`px-4 py-2 rounded-xl text-xs font-bold ${
                audioEnabled ? "bg-[#218C68] text-white" : "bg-gray-300 text-gray-800"
              }`}
            >
              {audioEnabled ? "Enabled" : "Muted"}
            </button>
          </div>
        </div>
      </div>

      {/* Privacy & Data Control */}
      <div className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF]">
        <div className="flex items-center gap-2 mb-3">
          <ShieldCheck className="w-5 h-5 text-[#145A43]" />
          <h3 className="text-lg font-extrabold text-[#19324D]">Privacy, Safety & Responsible Design</h3>
        </div>
        <ul className="space-y-2 text-sm text-gray-700 list-disc pl-5 mb-5">
          <li>DHANADISHA does <strong>not</strong> require mandatory registration or login.</li>
          <li>DHANADISHA <strong>never collects or stores</strong> bank passwords, ATM PINs, UPI PINs, OTPs, or debit/credit card numbers.</li>
          <li>Educational scores and simulations are learning tools—not official credit scores or guaranteed scheme approvals.</li>
          <li>Essential lessons, banking topics, fraud rules, and calculators are cached locally for offline learning.</li>
        </ul>

        {!demoMode && (
          <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2 text-red-900 text-sm font-medium">
              <Lock className="w-4 h-4 shrink-0" />
              <span>Want to erase your saved household profile, budgets, and goals from the local database?</span>
            </div>
            {!confirmDelete ? (
              <button
                type="button"
                onClick={() => setConfirmDelete(true)}
                className="px-4 py-2 rounded-xl bg-red-600 text-white text-xs font-bold flex items-center gap-1.5"
              >
                <Trash2 className="w-4 h-4" />
                <span>Delete Saved Household Data</span>
              </button>
            ) : (
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setConfirmDelete(false)}
                  className="px-3 py-2 rounded-xl bg-white border text-xs font-bold"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleDeleteAll}
                  className="px-4 py-2 rounded-xl bg-red-700 text-white text-xs font-bold"
                >
                  Confirm Permanent Delete
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
