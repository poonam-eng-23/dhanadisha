import React, { useEffect, useState } from "react";
import { AlertCircle, ExternalLink, Landmark, Search } from "lucide-react";
import AudioPlayer from "../components/AudioPlayer";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

export default function BankingSchemes() {
  const { languageCode, showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [bridgeForm, setBridgeForm] = useState({
    state: "Karnataka",
    occupation: "Farmer",
    farming_category: "Small & Marginal Farmer",
    has_bank_account: true,
    owns_or_cultivates_land: true,
    annual_income_range: "Below ₹2,50,000",
  });
  const [bridgeResult, setBridgeResult] = useState(null);

  useEffect(() => {
    api.getSchemes().then(setData).catch((err) => showToast(err.message, "error"));
  }, []);

  const handleSchemeBridge = async (e) => {
    e.preventDefault();
    try {
      const res = await api.runSchemeBridge(bridgeForm);
      setBridgeResult(res);
      showToast("Preliminary SchemeBridge results ready");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const isKn = languageCode === "kn";

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF]">
        <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.schemesTitle")}</h2>
        <p className="text-xs text-gray-600 mt-1">{data.verification_notice}</p>
      </div>

      {/* SchemeBridge Preliminary Matcher */}
      <div className="card-surface bg-gradient-to-br from-[#E9F5EF] to-white rounded-2xl p-5 border border-[#218C68]/30 space-y-4">
        <div className="flex items-center gap-2">
          <Search className="w-5 h-5 text-[#145A43]" />
          <h3 className="font-extrabold text-lg text-[#145A43]">SchemeBridge — Preliminary Scheme Explorer</h3>
        </div>
        <form onSubmit={handleSchemeBridge} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div>
            <label className="text-xs font-bold text-gray-700">State</label>
            <input
              type="text"
              value={bridgeForm.state}
              onChange={(e) => setBridgeForm({ ...bridgeForm, state: e.target.value })}
              className="w-full mt-1 px-3 py-2 rounded-xl border bg-white text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-bold text-gray-700">Occupation</label>
            <select
              value={bridgeForm.occupation}
              onChange={(e) => setBridgeForm({ ...bridgeForm, occupation: e.target.value })}
              className="w-full mt-1 px-3 py-2 rounded-xl border bg-white text-sm"
            >
              <option>Farmer</option>
              <option>Agricultural labourer</option>
              <option>Rural household member</option>
              <option>Small business owner</option>
              <option>Student</option>
              <option>Other</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-bold text-gray-700">Farming Category</label>
            <select
              value={bridgeForm.farming_category}
              onChange={(e) => setBridgeForm({ ...bridgeForm, farming_category: e.target.value })}
              className="w-full mt-1 px-3 py-2 rounded-xl border bg-white text-sm"
            >
              <option>Small & Marginal Farmer</option>
              <option>Medium Farmer</option>
              <option>Tenant / Sharecropper</option>
              <option>Dairy / Livestock Farmer</option>
              <option>Non-Farming Household</option>
            </select>
          </div>
          <div className="flex flex-col justify-end gap-2">
            <label className="flex items-center gap-2 text-xs font-bold">
              <input
                type="checkbox"
                checked={bridgeForm.owns_or_cultivates_land}
                onChange={(e) => setBridgeForm({ ...bridgeForm, owns_or_cultivates_land: e.target.checked })}
                className="accent-[#145A43]"
              />
              <span>Owns or cultivates agricultural land</span>
            </label>
            <button type="submit" className="px-4 py-2 rounded-xl bg-[#145A43] text-white font-bold text-sm">
              Find Relevant Schemes
            </button>
          </div>
        </form>

        {bridgeResult && (
          <div className="space-y-3 pt-2">
            <div className="p-3 rounded-xl bg-[#FFF9EF] border border-[#E9A23B] text-xs text-[#19324D] flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-[#E9A23B] shrink-0 mt-0.5" />
              <span>{bridgeResult.preliminary_disclaimer}</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {bridgeResult.matched_schemes.map((m) => (
                <div key={m.id} className="p-4 rounded-xl bg-white border border-gray-200 shadow-sm">
                  <div className="text-[11px] font-bold text-[#218C68]">{m.category}</div>
                  <div className="font-extrabold text-[#19324D]">{isKn ? m.name_kn : m.name}</div>
                  <p className="text-xs text-gray-600 mt-1">{m.benefits}</p>
                  <div className="mt-2 flex items-center justify-between text-xs">
                    <span className="text-gray-500">{m.match_note}</span>
                    <a
                      href={m.official_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-[#145A43] font-bold inline-flex items-center gap-1 hover:underline"
                    >
                      <span>Official Portal</span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* 12 Banking Topics */}
      <div>
        <h3 className="text-lg font-extrabold text-[#19324D] mb-3 flex items-center gap-2">
          <Landmark className="w-5 h-5 text-[#218C68]" />
          <span>Essential Banking Concepts (12 Topics)</span>
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {data.banking_topics.map((topic) => {
            const title = isKn ? topic.title_kn : topic.title_en;
            const summary = isKn ? topic.summary_kn : topic.summary_en;
            return (
              <div key={topic.key} className="card-surface bg-white p-4 rounded-2xl border shadow-sm flex flex-col justify-between gap-3">
                <div>
                  <h4 className="font-extrabold text-[#145A43] text-sm">{title}</h4>
                  <p className="text-xs text-gray-700 mt-1.5 leading-relaxed">{summary}</p>
                </div>
                <AudioPlayer text={`${title}. ${summary}`} />
              </div>
            );
          })}
        </div>
      </div>

      {/* Official Government Schemes Directory */}
      <div>
        <h3 className="text-lg font-extrabold text-[#19324D] mb-3">Government Financial & Farmer Welfare Schemes</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.schemes.map((sc) => (
            <div key={sc.id} className="card-surface bg-white p-5 rounded-2xl border shadow-sm space-y-2 text-xs">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="px-2.5 py-0.5 rounded-full bg-[#E9F5EF] text-[#145A43] font-bold">{sc.category}</span>
                  <h4 className="font-extrabold text-base text-[#19324D] mt-1">{isKn ? sc.name_kn : sc.name}</h4>
                </div>
                <a
                  href={sc.official_url}
                  target="_blank"
                  rel="noreferrer"
                  className="px-3 py-1.5 rounded-lg bg-[#145A43] text-white font-bold inline-flex items-center gap-1 shrink-0"
                >
                  <span>Portal</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
              <p><strong>Purpose:</strong> {sc.purpose}</p>
              <p><strong>Benefits:</strong> {sc.benefits}</p>
              <p><strong>Eligibility:</strong> {sc.eligibility}</p>
              <p><strong>Documents:</strong> {sc.documents}</p>
              <p><strong>How to Apply:</strong> {sc.how_to_apply}</p>
              <p className="text-gray-600 italic"><strong>Important Conditions:</strong> {sc.conditions}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
