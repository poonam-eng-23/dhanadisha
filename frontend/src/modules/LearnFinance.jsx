import React, { useEffect, useState } from "react";
import { Award, BookOpen, CheckCircle2, ChevronRight, RefreshCw, Sparkles } from "lucide-react";
import AudioPlayer from "../components/AudioPlayer";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

export default function LearnFinance() {
  const { languageCode, explanationMode, selectedLessonSlug, setSelectedLessonSlug, showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [activeLesson, setActiveLesson] = useState(null);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizResult, setQuizResult] = useState(null);

  const load = async () => {
    try {
      const res = await api.getLearning();
      setData(res);
      if (selectedLessonSlug) {
        for (const mod of res.modules) {
          const found = mod.lessons.find((l) => l.slug === selectedLessonSlug);
          if (found) {
            setActiveLesson(found);
            setSelectedLessonSlug(null);
            break;
          }
        }
      } else if (!activeLesson && res.modules?.[0]?.lessons?.[0]) {
        setActiveLesson(res.modules[0].lessons[0]);
      }
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const selectLesson = (lesson) => {
    setActiveLesson(lesson);
    setQuizAnswers({});
    setQuizResult(null);
  };

  const handleSubmitQuiz = async (e) => {
    e.preventDefault();
    if (!activeLesson) return;
    const qs = activeLesson.quiz_questions || [];
    const answersArr = qs.map((_, i) => quizAnswers[i]);
    if (answersArr.some((a) => a === undefined)) {
      showToast("Please answer all quiz questions before submitting.", "error");
      return;
    }
    try {
      const res = await api.submitLessonQuiz(activeLesson.id, answersArr);
      setQuizResult(res);
      showToast(res.passed ? "Great job! Quiz passed!" : "Let's review the simpler lesson together!");
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleMarkComplete = async () => {
    if (!activeLesson) return;
    try {
      await api.completeLesson(activeLesson.id);
      showToast("Lesson marked as completed!");
      load();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const isKn = languageCode === "kn";
  const content = activeLesson ? (isKn ? activeLesson.content_kn : activeLesson.content_en) : null;

  return (
    <div className="space-y-6">
      {/* Header & Badges */}
      <div className="card-surface bg-white rounded-2xl p-5 shadow-sm border border-[#E9F5EF] flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.learnTitle")}</h2>
          <p className="text-sm text-gray-600">
            Personalised for <strong>{data.user_level}</strong> level • Completed {data.completed_count} / {data.total_core_lessons} categories
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {data.badges.map((b) => (
            <span key={b.id} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#FFF9EF] border border-[#E9A23B] text-xs font-bold text-[#19324D]">
              <Award className="w-4 h-4 text-[#E9A23B]" />
              {b.title}
            </span>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* 12 Categories List */}
        <div className="lg:col-span-4 space-y-2.5 max-h-[75vh] overflow-y-auto pr-1">
          {data.modules.map((mod) => {
            const coreLesson = mod.lessons.find((l) => !l.is_remedial) || mod.lessons[0];
            const remedial = mod.lessons.find((l) => l.is_remedial);
            const isSelected = activeLesson && mod.lessons.some((l) => l.id === activeLesson.id);
            return (
              <div
                key={mod.id}
                className={`card-surface rounded-2xl p-3.5 border transition ${
                  isSelected ? "bg-[#E9F5EF] border-[#145A43]" : "bg-white border-gray-200 hover:border-[#218C68]"
                }`}
              >
                <button
                  type="button"
                  onClick={() => coreLesson && selectLesson(coreLesson)}
                  className="w-full text-left flex items-start justify-between gap-2"
                >
                  <div>
                    <div className="text-[11px] font-bold text-[#218C68]">Category {mod.order_index}</div>
                    <div className="font-extrabold text-sm text-[#19324D]">
                      {isKn ? mod.title_kn : mod.title_en}
                    </div>
                    <div className="text-xs text-gray-600 mt-0.5 line-clamp-2">
                      {isKn ? mod.description_kn : mod.description_en}
                    </div>
                  </div>
                  {coreLesson?.completed ? (
                    <CheckCircle2 className="w-5 h-5 text-[#218C68] shrink-0" />
                  ) : (
                    <ChevronRight className="w-5 h-5 text-gray-400 shrink-0" />
                  )}
                </button>
                {remedial && (
                  <button
                    type="button"
                    onClick={() => selectLesson(remedial)}
                    className="mt-2 text-[11px] font-bold text-[#145A43] underline flex items-center gap-1"
                  >
                    <Sparkles className="w-3 h-3" /> Open Simpler Step-by-Step Version
                  </button>
                )}
              </div>
            );
          })}
        </div>

        {/* Active Lesson Reader & Quiz */}
        <div className="lg:col-span-8">
          {activeLesson && content && (
            <div className="card-surface bg-white rounded-2xl p-6 shadow-sm border border-[#E9F5EF] space-y-5">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-gray-100 pb-4">
                <div>
                  <span className="inline-block px-2.5 py-0.5 rounded-full bg-[#E9F5EF] text-[#145A43] text-xs font-bold mb-1.5">
                    {activeLesson.is_remedial ? "Simplified Adaptive Lesson" : `${activeLesson.level} Level`}
                  </span>
                  <h3 className="text-2xl font-extrabold text-[#19324D]">{content.title}</h3>
                  <p className="text-sm text-gray-600 mt-1">{content.intro}</p>
                </div>
                <AudioPlayer
                  text={`${content.title}. ${content.intro}. ${content.explanation}. ${content.rural_example}`}
                  label="Listen to Lesson"
                />
              </div>

              {/* Learning Objectives */}
              <div className="bg-[#F4F6F5] p-4 rounded-xl">
                <div className="font-bold text-xs uppercase tracking-wider text-[#145A43] mb-2">Learning Objectives</div>
                <ul className="list-disc pl-5 space-y-1 text-sm text-[#19324D]">
                  {(content.objectives || []).map((obj, idx) => (
                    <li key={idx}>{obj}</li>
                  ))}
                </ul>
              </div>

              {/* Simple Language Explanation */}
              <div>
                <h4 className="font-extrabold text-[#19324D] mb-1.5 flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-[#218C68]" />
                  <span>Easy Explanation</span>
                </h4>
                <p className="text-sm sm:text-base leading-relaxed text-gray-800">{content.explanation}</p>
                {explanationMode === "advanced" && content.advanced_note && (
                  <div className="mt-3 p-3.5 rounded-xl bg-[#19324D] text-white text-xs sm:text-sm">
                    <strong>Detailed Insight:</strong> {content.advanced_note}
                  </div>
                )}
              </div>

              {/* Visual Step Diagram */}
              {content.diagram_steps && (
                <div>
                  <div className="font-bold text-xs uppercase tracking-wider text-[#145A43] mb-2">Visual Flow</div>
                  <div className="grid grid-cols-1 sm:grid-cols-4 gap-2.5">
                    {content.diagram_steps.map((st, idx) => (
                      <div key={idx} className="p-3 rounded-xl bg-[#E9F5EF] border border-[#218C68]/20 text-center">
                        <div className="w-6 h-6 rounded-full bg-[#145A43] text-white text-xs font-extrabold flex items-center justify-center mx-auto mb-1.5">
                          {idx + 1}
                        </div>
                        <div className="text-xs font-bold text-[#19324D]">{st}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Real-Life Rural Example & Practical Calculation */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/40">
                  <div className="font-bold text-xs text-[#19324D] uppercase mb-1">Real-Life Rural Example</div>
                  <p className="text-sm text-gray-800">{content.rural_example}</p>
                </div>
                <div className="p-4 rounded-xl bg-[#E9F5EF] border border-[#218C68]/30">
                  <div className="font-bold text-xs text-[#145A43] uppercase mb-1">Practical Example</div>
                  <p className="text-sm font-semibold text-[#19324D]">{content.practical_example}</p>
                </div>
              </div>

              {/* Terms & Key Takeaways */}
              {content.terms && (
                <div>
                  <div className="font-bold text-sm text-[#19324D] mb-2">Important Terms</div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {content.terms.map((tm, i) => (
                      <div key={i} className="p-3 rounded-xl border border-gray-200 bg-gray-50 text-xs">
                        <strong className="text-[#145A43]">{tm.term}: </strong>
                        <span className="text-gray-700">{tm.definition}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="p-4 rounded-xl bg-[#145A43] text-white">
                <div className="font-bold text-xs uppercase text-[#E9A23B] mb-1">Key Takeaways</div>
                <ul className="list-disc pl-5 space-y-1 text-sm">
                  {(content.takeaways || []).map((tk, i) => <li key={i}>{tk}</li>)}
                </ul>
              </div>

              {/* Short Quiz + Adaptive Learning */}
              <form onSubmit={handleSubmitQuiz} className="border-t border-gray-200 pt-5 space-y-4">
                <h4 className="font-extrabold text-lg text-[#19324D]">Quick Understanding Check</h4>
                {(activeLesson.quiz_questions || []).map((q, qIdx) => {
                  const opts = isKn && q.options_kn ? q.options_kn : q.options_en;
                  const prompt = isKn && q.question_kn ? q.question_kn : q.question_en;
                  return (
                    <div key={qIdx} className="p-4 rounded-xl bg-[#F4F6F5] space-y-2">
                      <div className="font-bold text-sm text-[#19324D]">
                        {qIdx + 1}. {prompt}
                      </div>
                      <div className="space-y-1.5">
                        {opts.map((opt, oIdx) => (
                          <label key={oIdx} className="flex items-center gap-2.5 p-2 rounded-lg bg-white border cursor-pointer text-sm">
                            <input
                              type="radio"
                              name={`quiz-${activeLesson.id}-${qIdx}`}
                              checked={quizAnswers[qIdx] === oIdx}
                              onChange={() => setQuizAnswers({ ...quizAnswers, [qIdx]: oIdx })}
                              className="accent-[#145A43]"
                            />
                            <span>{opt}</span>
                          </label>
                        ))}
                      </div>
                      {quizResult?.feedback?.[qIdx] && (
                        <div
                          className={`text-xs font-semibold p-2 rounded-lg ${
                            quizResult.feedback[qIdx].is_correct ? "bg-[#E9F5EF] text-[#145A43]" : "bg-orange-100 text-orange-900"
                          }`}
                        >
                          {quizResult.feedback[qIdx].is_correct ? "Correct! " : "Let's review: "}
                          {isKn ? quizResult.feedback[qIdx].explanation_kn : quizResult.feedback[qIdx].explanation_en}
                        </div>
                      )}
                    </div>
                  );
                })}

                {quizResult?.needs_remedial && quizResult.remedial_lesson && (
                  <div className="p-4 rounded-xl bg-[#FFF9EF] border-2 border-[#E9A23B] flex flex-wrap items-center justify-between gap-3">
                    <div className="text-sm text-[#19324D]">
                      <strong>Adaptive Recommendation:</strong> Would you like a simpler step-by-step explanation of this topic?
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        const mod = data.modules.find((m) => m.lessons.some((l) => l.id === quizResult.remedial_lesson.id));
                        const rem = mod?.lessons.find((l) => l.id === quizResult.remedial_lesson.id);
                        if (rem) selectLesson(rem);
                      }}
                      className="px-4 py-2 rounded-xl bg-[#E9A23B] text-[#19324D] font-bold text-xs flex items-center gap-1.5"
                    >
                      <RefreshCw className="w-4 h-4" />
                      <span>Open Simpler Lesson</span>
                    </button>
                  </div>
                )}

                <div className="flex flex-wrap gap-3">
                  <button
                    type="submit"
                    className="px-5 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm hover:bg-[#218C68]"
                  >
                    Check Quiz Answers
                  </button>
                  <button
                    type="button"
                    onClick={handleMarkComplete}
                    className="px-5 py-2.5 rounded-xl bg-[#E9F5EF] text-[#145A43] font-bold text-sm hover:bg-[#d7ede1] flex items-center gap-2"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    <span>{activeLesson.completed ? "Completed" : "Mark as Completed"}</span>
                  </button>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
