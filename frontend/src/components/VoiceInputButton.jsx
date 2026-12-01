import React, { useState } from "react";
import { Mic, MicOff } from "lucide-react";
import { useApp } from "../context/AppContext";
import { getLanguageMeta } from "../translations";

export default function VoiceInputButton({ onTranscript }) {
  const { languageCode, t, showToast } = useApp();
  const [listening, setListening] = useState(false);

  const SpeechRecognition =
    typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

  const startListening = () => {
    if (!SpeechRecognition) {
      showToast("Voice recognition is not supported in this browser; please type your question.", "error");
      return;
    }
    const recognition = new SpeechRecognition();
    const meta = getLanguageMeta(languageCode);
    recognition.lang = meta.speechLocale || "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    setListening(true);
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      onTranscript(transcript);
      setListening(false);
    };
    recognition.onerror = () => {
      setListening(false);
      showToast("Could not hear clearly. Please try again or type your question.", "error");
    };
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  return (
    <button
      type="button"
      onClick={startListening}
      disabled={listening}
      className={`inline-flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-sm transition ${
        listening
          ? "bg-[#E9A23B] text-[#19324D] animate-pulse"
          : "bg-[#145A43] text-white hover:bg-[#218C68]"
      }`}
      title={t("common.speakQuestion")}
    >
      {listening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
      <span>{listening ? "Listening..." : t("common.speakQuestion")}</span>
    </button>
  );
}
