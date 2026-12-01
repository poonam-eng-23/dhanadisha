import React, { useEffect, useState } from "react";
import { Play, Zap } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

export default function FutureShock() {
  const { languageCode, showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [selected, setSelected] = useState(null);
  const [inputs, setInputs] = useState({});
  const [result, setResult] = useState(null);

  const load = async () => {
    try {
      const res = await api.getSimulations();
      setData(res);
      if (!selected && res.scenarios?.[0]) {
        setSelected(res.scenarios[0]);
        setInputs(res.scenarios[0].default_inputs);
      }
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const chooseScenario = (sc) => {
    setSelected(sc);
    setInputs(sc.default_inputs);
    setResult(null);
  };

  const handleRun = async (e) => {
    e.preventDefault();
    if (!selected) return;
    try {
      const cleanInputs = {};
      Object.entries(inputs).forEach(([k, v]) => {
        cleanInputs[k] = Number(v) || 0;
      });
      const res = await api.runSimulation({ scenario_key: selected.scenario_key, inputs: cleanInputs });
      setResult(res);
      showToast(`Simulation complete — Planning Awareness Score: ${res.planning_score}/100`);
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data || !selected) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const isKn = languageCode === "kn";

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF]">
        <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.futureshockTitle")}</h2>
        <p className="text-xs text-gray-600 mt-1">
          Practise handling real rural financial shocks using fictional scenarios—zero real money at risk.
        </p>
      </div>

      {/* 6 Scenario Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {data.scenarios.map((sc) => {
          const active = sc.scenario_key === selected.scenario_key;
          return (
            <button
              key={sc.scenario_key}
              type="button"
              onClick={() => chooseScenario(sc)}
              className={`card-surface p-4 rounded-2xl border text-left transition ${
                active ? "bg-[#145A43] text-white border-[#145A43] shadow-md" : "bg-white text-[#19324D] border-gray-200 hover:border-[#218C68]"
              }`}
            >
              <div className="flex items-center gap-2 font-extrabold text-sm">
                <Zap className={`w-4 h-4 ${active ? "text-[#E9A23B]" : "text-[#218C68]"}`} />
                <span>{isKn ? sc.title_kn : sc.title_en}</span>
              </div>
              <p className={`text-xs mt-1.5 line-clamp-2 ${active ? "text-[#E9F5EF]" : "text-gray-600"}`}>
                {isKn ? sc.situation_kn : sc.situation_en}
              </p>
            </button>
          );
        })}
      </div>

      {/* Interactive Decision & Outcome Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <form onSubmit={handleRun} className="lg:col-span-5 card-surface bg-white rounded-2xl p-5 border space-y-4">
          <div>
            <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-[#FFF9EF] text-[#19324D] border border-[#E9A23B]/40">
              Fictional Practice Scenario
            </span>
            <h3 className="font-extrabold text-lg text-[#19324D] mt-1.5">
              {isKn ? selected.title_kn : selected.title_en}
            </h3>
            <p className="text-xs sm:text-sm text-gray-700 mt-1">
              {isKn ? selected.situation_kn : selected.situation_en}
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {Object.entries(inputs).map(([key, val]) => (
              <div key={key}>
                <label className="text-xs font-bold text-gray-700 capitalize">{key.replace(/_/g, " ")}</label>
                <input
                  type="number"
                  min="0"
                  value={val}
                  onChange={(e) => setInputs({ ...inputs, [key]: e.target.value })}
                  className="w-full mt-1 px-3 py-2 rounded-xl border text-sm"
                />
              </div>
            ))}
          </div>

          <button
            type="submit"
            className="w-full py-3 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center justify-center gap-2 hover:bg-[#218C68]"
          >
            <Play className="w-4 h-4" />
            <span>Run Simulation & Compare</span>
          </button>
        </form>

        <div className="lg:col-span-7 card-surface bg-white rounded-2xl p-5 border space-y-4">
          {!result ? (
            <div className="py-16 text-center text-gray-500 text-sm">
              Adjust your amounts on the left and click <strong>Run Simulation & Compare</strong> to see before-and-after impact.
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="font-extrabold text-lg text-[#145A43]">Before vs After Financial Outcome</h4>
                <span className="px-3 py-1 rounded-full bg-[#FFF9EF] border border-[#E9A23B] text-xs font-extrabold text-[#19324D]">
                  Planning Awareness Score: {result.planning_score}/100
                </span>
              </div>

              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={result.chart_data}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                    <Legend />
                    <Bar dataKey="before" name="Before" fill="#E9A23B" />
                    <Bar dataKey="after" name="After Decision" fill="#218C68" />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="p-3.5 rounded-xl bg-[#E9F5EF] text-sm text-[#19324D]">
                <strong>Outcome:</strong> {result.result_explanation}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                <div className="p-3.5 rounded-xl bg-[#F4F6F5]">
                  <div className="font-bold text-[#145A43] mb-1">Alternative Approaches</div>
                  <ul className="list-disc pl-4 space-y-1 text-gray-700">
                    {result.alternatives.map((a, i) => <li key={i}>{a}</li>)}
                  </ul>
                </div>
                <div className="p-3.5 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/40">
                  <div className="font-bold text-[#19324D] mb-1">Key Learning Takeaway</div>
                  <p className="text-gray-800">{result.takeaway}</p>
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {data.history.length > 0 && (
        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h4 className="font-bold text-sm text-[#19324D] mb-2">Recent Simulation Practice History</h4>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            {data.history.slice(0, 6).map((h) => (
              <div key={h.id} className="p-3 rounded-xl bg-[#F4F6F5] text-xs">
                <div className="font-bold text-[#145A43]">{h.scenario_title}</div>
                <div className="text-gray-600">Planning Score: {h.planning_score}/100</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
