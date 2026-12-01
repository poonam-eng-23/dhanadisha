import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, PhoneCall, ShieldAlert, ShieldCheck } from "lucide-react";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";
import { localAnalyzeFraudText } from "../services/localCalculators";

const FRAUD_TOPICS = [
  "UPI Fraud Awareness",
  "Fake Bank Calls",
  "Fake SMS Messages",
  "Phishing Links",
  "OTP Scams",
  "ATM Safety",
  "Debit Card Safety",
  "Fake Loan Offers",
  "Fake Investment Promises",
  "Impersonation Scams",
  "Social Engineering Awareness",
];

export default function FraudShield() {
  const { languageCode, showToast, t } = useApp();
  const [data, setData] = useState(null);
  const [msgText, setMsgText] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [quizFeedback, setQuizFeedback] = useState({});

  useEffect(() => {
    api.getFraudCenter().then(setData).catch((err) => showToast(err.message, "error"));
  }, []);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (msgText.trim().length < 3) {
      showToast("Paste a suspicious SMS or WhatsApp message to inspect.", "error");
      return;
    }
    try {
      const res = await api.analyzeFraudMessage({ message_text: msgText, language_code: languageCode });
      setAnalysis(res);
    } catch {
      setAnalysis(localAnalyzeFraudText(msgText));
    }
  };

  const handleQuizAnswer = async (exerciseId, selectedSuspicious) => {
    try {
      const res = await api.submitFraudQuiz({ exercise_id: exerciseId, selected_suspicious: selectedSuspicious });
      setQuizFeedback({ ...quizFeedback, [exerciseId]: res });
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!data) return <div className="p-6 font-bold text-[#145A43]">{t("common.loading")}</div>;

  const isKn = languageCode === "kn";

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF]">
        <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.fraudshieldTitle")}</h2>
        <div className="flex flex-wrap gap-1.5 mt-3">
          {FRAUD_TOPICS.map((tp) => (
            <span key={tp} className="px-2.5 py-1 rounded-full bg-[#E9F5EF] text-[#145A43] text-[11px] font-bold">
              {tp}
            </span>
          ))}
        </div>
      </div>

      {/* A. Suspicious Message Learning Tool */}
      <div className="card-surface bg-white rounded-2xl p-5 border space-y-4">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-[#E9A23B]" />
          <h3 className="font-extrabold text-lg text-[#19324D]">Suspicious Message Learning Tool</h3>
        </div>
        <p className="text-xs text-gray-600">
          Paste any SMS, WhatsApp, or message text to spot red flags. Never paste real OTPs, PINs, or passwords.
        </p>

        <form onSubmit={handleAnalyze} className="space-y-3">
          <textarea
            rows={3}
            placeholder="Example: URGENT! Your KYC expired. Click http://bit.ly/update-kyc and share OTP within 2 hours..."
            value={msgText}
            onChange={(e) => setMsgText(e.target.value)}
            className="w-full p-3 rounded-xl border text-sm"
          />
          <div className="flex flex-wrap gap-2">
            <button type="submit" className="px-5 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm">
              Check Warning Signs
            </button>
            <button
              type="button"
              onClick={() =>
                setMsgText("ALERT: Your bank account will be blocked today! Click http://bit.ly/kyc-now and enter OTP & ATM PIN immediately.")
              }
              className="px-4 py-2.5 rounded-xl bg-[#F4F6F5] text-[#19324D] font-bold text-xs"
            >
              Try Sample Scam Message
            </button>
          </div>
        </form>

        {analysis && (
          <div className="p-4 rounded-2xl bg-[#FFF9EF] border border-[#E9A23B] space-y-3">
            <div className="flex items-center justify-between">
              <span className="font-extrabold text-[#19324D]">Result: {analysis.risk_level}</span>
              <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-white border">
                {analysis.warning_count} Warning Sign(s)
              </span>
            </div>
            {analysis.warnings.length > 0 ? (
              <ul className="space-y-2 text-xs">
                {analysis.warnings.map((w, i) => (
                  <li key={i} className="p-2.5 rounded-lg bg-white border border-orange-200">
                    <strong className="text-red-700">{w.flag}: </strong>
                    <span className="text-gray-700">{w.reason}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-xs text-gray-700">No common keyword traps spotted, but always verify unknown senders independently.</p>
            )}
            <div className="text-xs text-[#19324D]">
              <strong>Recommended Safe Next Steps:</strong>
              <ul className="list-disc pl-5 mt-1 space-y-0.5">
                {analysis.safe_next_steps.map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>
            <div className="p-2.5 rounded-lg bg-white text-[11px] font-semibold text-gray-700 flex items-start gap-1.5">
              <AlertTriangle className="w-4 h-4 text-[#E9A23B] shrink-0" />
              <span>{analysis.disclaimer}</span>
            </div>
          </div>
        )}
      </div>

      {/* B. Interactive Fraud Identification Quiz */}
      <div className="card-surface bg-white rounded-2xl p-5 border space-y-4">
        <h3 className="font-extrabold text-lg text-[#19324D]">Interactive Fraud Identification Quiz (Fictional Examples)</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.exercises.map((ex) => {
            const fb = quizFeedback[ex.id];
            return (
              <div key={ex.id} className="p-4 rounded-2xl bg-[#F4F6F5] border space-y-3">
                <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-white text-[#145A43] border">
                  {ex.topic}
                </span>
                <p className="text-sm font-medium text-[#19324D] bg-white p-3 rounded-xl border">
                  “{isKn ? ex.message_kn : ex.message_en}”
                </p>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => handleQuizAnswer(ex.id, false)}
                    className="flex-1 py-2 rounded-xl bg-[#E9F5EF] text-[#145A43] font-bold text-xs"
                  >
                    Looks Safe
                  </button>
                  <button
                    type="button"
                    onClick={() => handleQuizAnswer(ex.id, true)}
                    className="flex-1 py-2 rounded-xl bg-[#E9A23B] text-[#19324D] font-bold text-xs"
                  >
                    Suspicious / Scam
                  </button>
                </div>
                {fb && (
                  <div className={`p-3 rounded-xl text-xs space-y-1 ${fb.is_correct ? "bg-[#E9F5EF] text-[#145A43]" : "bg-orange-100 text-[#19324D]"}`}>
                    <div className="font-extrabold flex items-center gap-1">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>{fb.is_correct ? "Correct!" : "Review carefully:"}</span>
                    </div>
                    <p>{isKn ? fb.explanation_kn : fb.explanation_en}</p>
                    <p><strong>What to do:</strong> {isKn ? fb.safe_action_kn : fb.safe_action_en}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* C. Banking Safety Guide & D. Fraud Reporting Guide */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-white rounded-2xl p-5 border space-y-2.5">
          <h3 className="font-extrabold text-base text-[#145A43] flex items-center gap-2">
            <ShieldCheck className="w-5 h-5" />
            <span>Banking Safety Golden Rules</span>
          </h3>
          <ul className="list-disc pl-5 space-y-1.5 text-sm text-gray-700">
            {data.safety_rules.map((r, i) => <li key={i}>{r}</li>)}
          </ul>
        </div>

        <div className="card-surface bg-[#19324D] text-white rounded-2xl p-5 space-y-3">
          <div className="flex items-center gap-2">
            <PhoneCall className="w-5 h-5 text-[#E9A23B]" />
            <h3 className="font-extrabold text-base">Official Fraud Reporting Guide (India)</h3>
          </div>
          <div className="text-3xl font-extrabold text-[#E9A23B]">Helpline: {data.reporting_guide.helpline}</div>
          <p className="text-xs sm:text-sm text-gray-200 leading-relaxed">{data.reporting_guide.instructions}</p>
          <a
            href={data.reporting_guide.portal}
            target="_blank"
            rel="noreferrer"
            className="inline-block px-4 py-2 rounded-xl bg-[#218C68] text-white text-xs font-bold hover:bg-[#E9A23B] hover:text-[#19324D]"
          >
            Visit cybercrime.gov.in
          </a>
        </div>
      </div>
    </div>
  );
}
