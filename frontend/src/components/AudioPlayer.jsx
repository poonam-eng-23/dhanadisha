import React, { useEffect, useState } from "react";
import { Volume2, Square } from "lucide-react";
import { useApp } from "../context/AppContext";
import { getLanguageMeta } from "../translations";

export default function AudioPlayer({ text, label }) {
  const { languageCode, t } = useApp();
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    return () => {
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, [text]);

  const handleToggle = () => {
    if (!window.speechSynthesis) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const meta = getLanguageMeta(languageCode);
    utterance.lang = meta.speechLocale || "en-IN";
    utterance.rate = 0.92;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  if (typeof window === "undefined" || !("speechSynthesis" in window)) {
    return null;
  }

  return (
    <button
      type="button"
      onClick={handleToggle}
      className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-sm font-semibold transition ${
        speaking
          ? "bg-[#E9A23B] text-[#19324D]"
          : "bg-[#E9F5EF] text-[#145A43] hover:bg-[#d5ece0]"
      }`}
    >
      {speaking ? <Square className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
      <span>{speaking ? t("common.stopListening") : label || t("common.listen")}</span>
    </button>
  );
}
