import React, { useEffect, useState } from "react";
import { Award, BookOpen, CheckCircle2, Download, TrendingUp } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

export default function MyProgress() {
  const { languageCode, navigateToLesson, showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [mode, setMode] = useState("initial");
  const [answers, setAnswers] = useState({});
  const [latestSubmission, setLatestSubmission] = useState(null);
  const [shuffledQuestions, setShuffledQuestions] = useState([]);

  const load = async () => {
    try {
      const res = await api.getAssessments();
      setData(res);
      // Randomise question order
      const copy = [...(res.questions || [])].sort(() => Math.random() - 0.5);
      setShuffledQuestions(copy);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (Object.keys(answers).length < shuffledQuestions.length) {
      showToast("Please answer all questions to receive an accurate literacy score.", "error");
      return;
    }
    try {
      const res = await api.submitAssessment({ assessment_type: mode, answers });
      setLatestSubmission(res);
      showToast(`Assessment complete: ${res.score_percent}%`);
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const isKn = languageCode === "kn";
  const cmp = data.comparison;
  const latestResult = latestSubmission || data.results_history[data.results_history.length - 1];
  const topicChartData = latestResult
    ? Object.entries(latestResult.category_scores || {}).map(([category, score]) => ({ category, score }))
    : [];

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF] flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.progressTitle")}</h2>
          <p className="text-xs text-gray-600">
            Measure real financial literacy improvement by comparing Initial and Final Assessments.
          </p>
        </div>
        <button
          type="button"
          onClick={() => api.downloadCsvReport("/api/assessments/report", "dhanadisha_learning_report.csv")}
          className="px-4 py-2 rounded-xl bg-[#FFF9EF] border border-[#E9A23B] text-[#19324D] font-bold text-xs flex items-center gap-1.5"
        >
          <Download className="w-4 h-4" />
          <span>Download Learning Report</span>
        </button>
      </div>

      {/* Initial vs Final Comparison & Streak */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-3.5">
        <div className="card-surface bg-white p-4 rounded-2xl border">
          <div className="text-xs text-gray-500 font-bold">Initial Assessment</div>
          <div className="text-2xl font-extrabold text-[#19324D]">
            {cmp.initial_score !== null ? `${cmp.initial_score}%` : "Not taken"}
          </div>
        </div>
        <div className="card-surface bg-white p-4 rounded-2xl border">
          <div className="text-xs text-gray-500 font-bold">Final Assessment</div>
          <div className="text-2xl font-extrabold text-[#145A43]">
            {cmp.final_score !== null ? `${cmp.final_score}%` : "Not taken"}
          </div>
        </div>
        <div className="card-surface bg-[#E9F5EF] p-4 rounded-2xl border border-[#218C68]/30">
          <div className="text-xs text-[#145A43] font-bold">Measured Score Change</div>
          <div className="text-2xl font-extrabold text-[#145A43]">
            {cmp.verified_improvement
              ? `${cmp.improvement_difference >= 0 ? "+" : ""}${cmp.improvement_difference}%`
              : "Take both tests"}
          </div>
        </div>
        <div className="card-surface bg-[#FFF9EF] p-4 rounded-2xl border border-[#E9A23B]/40">
          <div className="text-xs text-[#19324D] font-bold">Lessons & Streak</div>
          <div className="text-xl font-extrabold text-[#19324D]">
            {data.completed_lessons_count} lessons • {data.streak_days}d streak
          </div>
        </div>
      </div>

      {/* Topic-Wise Performance & Recommendations */}
      {latestResult && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="card-surface bg-white rounded-2xl p-5 border">
            <h3 className="font-extrabold text-[#19324D] mb-3 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-[#218C68]" />
              <span>Topic-Wise Performance ({latestResult.score_percent}%)</span>
            </h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topicChartData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" domain={[0, 100]} />
                  <YAxis dataKey="category" type="category" width={130} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v) => `${v}%`} />
                  <Bar dataKey="score" fill="#218C68" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card-surface bg-white rounded-2xl p-5 border space-y-3">
            <h3 className="font-extrabold text-[#19324D] flex items-center gap-2">
              <Award className="w-5 h-5 text-[#E9A23B]" />
              <span>Strengths, Weak Areas & Recommended Lessons</span>
            </h3>
            <div>
              <div className="text-xs font-bold text-[#145A43]">Strong Knowledge Areas</div>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {latestResult.strong_areas.length ? (
                  latestResult.strong_areas.map((a) => (
                    <span key={a} className="px-2.5 py-1 rounded-full bg-[#E9F5EF] text-[#145A43] text-xs font-bold">{a}</span>
                  ))
                ) : (
                  <span className="text-xs text-gray-500">Complete lessons to build strong categories.</span>
                )}
              </div>
            </div>
            <div>
              <div className="text-xs font-bold text-[#E9A23B]">Areas to Strengthen</div>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {latestResult.weak_areas.length ? (
                  latestResult.weak_areas.map((a) => (
                    <span key={a} className="px-2.5 py-1 rounded-full bg-[#FFF9EF] border border-[#E9A23B] text-[#19324D] text-xs font-bold">{a}</span>
                  ))
                ) : (
                  <span className="text-xs text-[#145A43] font-semibold">Great! No weak areas in your latest assessment.</span>
                )}
              </div>
            </div>
            {latestResult.recommended_lesson_slugs?.length > 0 && (
              <div>
                <div className="text-xs font-bold text-[#19324D] mb-1.5">Recommended Lessons</div>
                <div className="flex flex-wrap gap-2">
                  {latestResult.recommended_lesson_slugs.map((slug) => (
                    <button
                      key={slug}
                      type="button"
                      onClick={() => navigateToLesson(slug)}
                      className="px-3 py-1.5 rounded-xl bg-[#145A43] text-white text-xs font-bold inline-flex items-center gap-1"
                    >
                      <BookOpen className="w-3.5 h-3.5" />
                      <span>{slug.replace(/-/g, " ")}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Assessment Runner */}
      <form onSubmit={handleSubmit} className="card-surface bg-white rounded-2xl p-6 border space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-extrabold text-lg text-[#19324D]">Financial Literacy Assessment</h3>
            <p className="text-xs text-gray-600">Randomised questions across all 8 financial literacy categories.</p>
          </div>
          <div className="flex gap-2">
            {[
              { id: "initial", label: "Initial Assessment" },
              { id: "final", label: "Final Assessment" },
            ].map((m) => (
              <button
                key={m.id}
                type="button"
                onClick={() => {
                  setMode(m.id);
                  setAnswers({});
                  setLatestSubmission(null);
                }}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold ${
                  mode === m.id ? "bg-[#145A43] text-white" : "bg-[#F4F6F5] text-[#19324D]"
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {shuffledQuestions.map((q, idx) => {
            const qData = isKn ? q.question_kn : q.question_en;
            const fb = latestSubmission?.explanations?.find((e) => e.question_id === q.id);
            return (
              <div key={q.id} className="p-4 rounded-xl bg-[#F4F6F5] space-y-2">
                <div className="text-[11px] font-bold text-[#218C68]">{q.category}</div>
                <div className="font-bold text-sm text-[#19324D]">
                  {idx + 1}. {qData.prompt}
                </div>
                <div className="space-y-1.5">
                  {qData.options.map((opt, oIdx) => (
                    <label key={oIdx} className="flex items-center gap-2 p-2 rounded-lg bg-white border text-xs cursor-pointer">
                      <input
                        type="radio"
                        name={`ass-${q.id}`}
                        checked={answers[q.id] === oIdx}
                        onChange={() => setAnswers({ ...answers, [q.id]: oIdx })}
                        className="accent-[#145A43]"
                      />
                      <span>{opt}</span>
                    </label>
                  ))}
                </div>
                {fb && (
                  <div className={`p-2 rounded-lg text-xs font-semibold flex items-start gap-1.5 ${fb.is_correct ? "bg-[#E9F5EF] text-[#145A43]" : "bg-orange-100 text-[#19324D]"}`}>
                    <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
                    <span>{isKn ? fb.explanation_kn : fb.explanation_en}</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        <button type="submit" className="px-6 py-3 rounded-xl bg-[#145A43] text-white font-bold text-sm hover:bg-[#218C68]">
          Submit {mode === "initial" ? "Initial" : "Final"} Assessment
        </button>
      </form>
    </div>
  );
}
