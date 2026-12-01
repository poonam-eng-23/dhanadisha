import React, { useState } from "react";
import { BookOpen, MessageCircle, Send } from "lucide-react";
import AudioPlayer from "../components/AudioPlayer";
import VoiceInputButton from "../components/VoiceInputButton";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

const SAMPLE_QUESTIONS = [
  "What is a savings account?",
  "How does UPI work?",
  "What is Kisan Credit Card?",
  "How can I plan my farming expenses?",
  "What is loan interest?",
  "How do I calculate EMI?",
  "What is an emergency fund?",
  "How can I identify a fake banking message?",
];

export default function VoiceSaathi() {
  const { languageCode, profile, explanationMode, navigateToLesson, showToast, t } = useApp();
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);

  const submitQuestion = async (qText = question) => {
    const trimmed = qText.trim();
    if (trimmed.length < 2) {
      showToast("Please type or speak your financial question.", "error");
      return;
    }
    setLoading(true);
    try {
      const res = await api.askVoiceSaathi({
        question: trimmed,
        language_code: languageCode,
        learning_level: profile?.learning_level || "Beginner",
        explanation_mode: explanationMode || "simple",
      });
      setHistory((prev) => [{ q: trimmed, ...res }, ...prev]);
      setQuestion("");
    } catch (err) {
      showToast(err.message || "Voice Saathi is temporarily unavailable.", "error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF]">
        <div className="flex items-center gap-2">
          <MessageCircle className="w-6 h-6 text-[#145A43]" />
          <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.saathiTitle")}</h2>
        </div>
        <p className="text-xs text-gray-600 mt-1">
          Ask any financial question by typing or using your microphone. Review recognised voice text before submitting, and listen to answers aloud.
        </p>

        {/* Quick Question Chips */}
        <div className="flex flex-wrap gap-2 mt-4">
          {SAMPLE_QUESTIONS.map((sq) => (
            <button
              key={sq}
              type="button"
              onClick={() => setQuestion(sq)}
              className="px-3 py-1.5 rounded-full bg-[#E9F5EF] text-[#145A43] text-xs font-bold hover:bg-[#d5ece0]"
            >
              {sq}
            </button>
          ))}
        </div>

        {/* Input + Editable Voice Transcript */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submitQuestion();
          }}
          className="mt-4 space-y-3"
        >
          <textarea
            rows={2}
            placeholder="Ask anything in simple words (e.g. How should I divide harvest money?)"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            className="w-full p-3.5 rounded-xl border border-gray-300 text-sm focus:ring-2 focus:ring-[#218C68]"
          />
          <div className="flex flex-wrap items-center justify-between gap-3">
            <VoiceInputButton onTranscript={(txt) => setQuestion(txt)} />
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm flex items-center gap-2 hover:bg-[#218C68]"
            >
              <Send className="w-4 h-4" />
              <span>{loading ? t("common.loading") : "Ask Voice Saathi"}</span>
            </button>
          </div>
        </form>
      </div>

      {/* Responses */}
      <div className="space-y-4">
        {history.map((item, idx) => (
          <div key={idx} className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF] shadow-sm space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs font-bold text-[#218C68]">Your Question: “{item.q}”</div>
              <AudioPlayer text={`${item.answer} ${item.example || ""}`} />
            </div>

            <p className="text-sm sm:text-base text-[#19324D] leading-relaxed">{item.answer}</p>

            {item.example && (
              <div className="p-3.5 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/40 text-xs sm:text-sm text-[#19324D]">
                <strong>Rural Example:</strong> {item.example}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
              <div className="flex flex-wrap gap-1.5">
                {(item.follow_ups || []).map((fu, i) => (
                  <button
                    key={i}
                    type="button"
                    onClick={() => submitQuestion(fu)}
                    className="px-3 py-1 rounded-full bg-[#F4F6F5] hover:bg-[#E9F5EF] text-xs font-semibold text-[#145A43]"
                  >
                    + {fu}
                  </button>
                ))}
              </div>
              {item.recommended_lesson_slug && (
                <button
                  type="button"
                  onClick={() => navigateToLesson(item.recommended_lesson_slug)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-[#145A43] text-white text-xs font-bold"
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  <span>Open Recommended Lesson</span>
                </button>
              )}
            </div>

            <div className="text-[11px] text-gray-500 italic">{item.disclaimer}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
