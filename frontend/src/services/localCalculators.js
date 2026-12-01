// Offline-capable local calculation mirror matching the backend engine

export function localCalculateEMI({ principal, annual_interest_rate, tenure_months, processing_charges = 0, repayment_frequency = "monthly" }) {
  const p = Number(principal);
  const annual = Number(annual_interest_rate);
  const n = Number(tenure_months);
  const charges = Number(processing_charges || 0);
  if (!p || p <= 0 || !n || n <= 0 || annual < 0 || charges < 0) return null;

  const r = annual / 12 / 100;
  const emi = r === 0 ? p / n : (p * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1);
  const totalRepayment = emi * n;
  const totalInterest = Math.max(0, totalRepayment - p);
  const totalBorrowingCost = totalRepayment + charges;

  let periodic = emi;
  if (repayment_frequency === "weekly") periodic = (emi * 12) / 52;
  if (repayment_frequency === "quarterly") periodic = emi * 3;
  if (repayment_frequency === "seasonal") periodic = emi * 6;

  return {
    principal: Math.round(p * 100) / 100,
    annual_interest_rate: annual,
    tenure_months: n,
    processing_charges: charges,
    repayment_frequency,
    estimated_emi: Math.round(emi * 100) / 100,
    periodic_installment: Math.round(periodic * 100) / 100,
    total_interest: Math.round(totalInterest * 100) / 100,
    total_repayment: Math.round(totalRepayment * 100) / 100,
    total_borrowing_cost: Math.round(totalBorrowingCost * 100) / 100,
  };
}

export function localCalculateSavings({ target_amount, current_saved_amount, target_date }) {
  const target = Number(target_amount);
  const saved = Number(current_saved_amount || 0);
  if (!target || target <= 0 || !target_date) return null;
  const remaining = Math.max(0, target - saved);
  const days = Math.max(1, Math.ceil((new Date(target_date) - new Date()) / (1000 * 60 * 60 * 24)));
  const months = Math.max(1, days / 30.4375);
  const weeks = Math.max(1, days / 7);
  return {
    remaining_amount: Math.round(remaining * 100) / 100,
    required_monthly_savings: Math.round((remaining / months) * 100) / 100,
    required_weekly_savings: Math.round((remaining / weeks) * 100) / 100,
    progress_percentage: Math.min(100, Math.round((saved / target) * 1000) / 10),
  };
}

export function localAnalyzeFraudText(text) {
  const lower = (text || "").toLowerCase();
  const warnings = [];
  const rules = [
    { re: /\b(otp|pin|cvv|mpin|password)\b/, flag: "Requests OTP / PIN / Password" },
    { re: /(http:\/\/|https:\/\/|bit\.ly|tinyurl|\.xyz|click here)/, flag: "Contains unverified or shortened link" },
    { re: /\b(block|blocked|suspend|urgent|immediately|24 hours)\b/, flag: "Uses urgency or threat to rush you" },
    { re: /\b(lottery|prize|won|jackpot|reward|free gift)\b/, flag: "Promises unexpected prize or reward" },
  ];
  for (const r of rules) {
    if (r.re.test(lower)) warnings.push({ flag: r.flag, reason: "Offline safety check detected a common scam signal." });
  }
  return {
    risk_level: warnings.length >= 2 ? "High Caution" : warnings.length === 1 ? "Suspicious Signs Found" : "No Common Red Flags Detected",
    warning_count: warnings.length,
    warnings,
    safe_next_steps: ["Never share OTP or PIN", "Verify directly with your bank branch", "Report cyber fraud at 1930 / cybercrime.gov.in"],
    disclaimer: "Automated offline check only; cannot guarantee whether a message is genuine.",
  };
}
