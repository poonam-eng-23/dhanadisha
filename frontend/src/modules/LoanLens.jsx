import React, { useEffect, useState } from "react";
import { AlertTriangle, BookOpen, Calculator, Scale, Trash2 } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";
import { localCalculateEMI } from "../services/localCalculators";

export default function LoanLens() {
  const { showToast, t } = useApp();
  const [form, setForm] = useState({
    lender_label: "Crop Loan Estimate",
    loan_type: "Kisan Credit Card (KCC)",
    principal: 50000,
    annual_interest_rate: 9.0,
    tenure_months: 12,
    processing_charges: 250,
    repayment_frequency: "monthly",
    save_record: false,
  });
  const [result, setResult] = useState(null);
  const [savedLoans, setSavedLoans] = useState([]);

  const [offers, setOffers] = useState([
    { lender_label: "Bank KCC Offer", loan_type: "Crop Loan", principal: 50000, annual_interest_rate: 7.0, tenure_months: 12, processing_charges: 200 },
    { lender_label: "SHG / Cooperative", loan_type: "Allied Loan", principal: 50000, annual_interest_rate: 12.0, tenure_months: 12, processing_charges: 500 },
    { lender_label: "Informal High-Cost", loan_type: "Unsecured", principal: 50000, annual_interest_rate: 36.0, tenure_months: 12, processing_charges: 1500 },
  ]);
  const [comparison, setComparison] = useState(null);

  const loadLoans = () => api.getLoans().then((r) => setSavedLoans(r.loans || [])).catch(() => {});

  useEffect(() => {
    loadLoans();
    handleCalculate(null, false);
  }, []);

  const handleCalculate = async (e, save = false) => {
    if (e) e.preventDefault();
    const payload = {
      ...form,
      principal: Number(form.principal),
      annual_interest_rate: Number(form.annual_interest_rate),
      tenure_months: Number(form.tenure_months),
      processing_charges: Number(form.processing_charges || 0),
      save_record: save,
    };
    if (payload.principal <= 0 || payload.tenure_months <= 0 || payload.annual_interest_rate < 0) {
      showToast("Enter valid positive loan amount, tenure, and non-negative interest rate.", "error");
      return;
    }
    try {
      const res = await api.calculateLoan(payload);
      setResult(res);
      if (save) {
        showToast("Loan estimate saved to your household records");
        loadLoans();
      }
    } catch {
      const offlineRes = localCalculateEMI(payload);
      if (offlineRes) setResult({ ...offlineRes, schedule_preview: [], disclaimer: "Offline educational estimate." });
    }
  };

  const handleCompare = async (e) => {
    e.preventDefault();
    try {
      const res = await api.compareLoans({
        offers: offers.map((o) => ({
          ...o,
          principal: Number(o.principal),
          annual_interest_rate: Number(o.annual_interest_rate),
          tenure_months: Number(o.tenure_months),
          processing_charges: Number(o.processing_charges || 0),
        })),
      });
      setComparison(res);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="card-surface bg-white rounded-2xl p-5 border border-[#E9F5EF]">
        <h2 className="text-xl font-extrabold text-[#19324D]">{t("modules.loanlensTitle")}</h2>
        <p className="text-xs text-gray-600 mt-1">
          Understand EMI, interest, and processing fees before borrowing. LoanLens educates only and does not recommend lenders.
        </p>
      </div>

      {/* Calculator & Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <form onSubmit={(e) => handleCalculate(e, false)} className="lg:col-span-5 card-surface bg-white rounded-2xl p-5 border space-y-3">
          <h3 className="font-extrabold text-[#145A43] flex items-center gap-2">
            <Calculator className="w-5 h-5" />
            <span>Educational Loan Calculator</span>
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="sm:col-span-2">
              <label className="text-xs font-bold text-gray-700">Label / Loan Purpose</label>
              <input type="text" value={form.lender_label} onChange={(e) => setForm({ ...form, lender_label: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm" />
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Loan Amount (₹)</label>
              <input type="number" min="100" value={form.principal} onChange={(e) => setForm({ ...form, principal: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm" required />
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Annual Interest Rate (%)</label>
              <input type="number" min="0" max="100" step="0.1" value={form.annual_interest_rate} onChange={(e) => setForm({ ...form, annual_interest_rate: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm" required />
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Repayment Period (Months)</label>
              <input type="number" min="1" max="360" value={form.tenure_months} onChange={(e) => setForm({ ...form, tenure_months: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm" required />
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Processing Charges (₹)</label>
              <input type="number" min="0" value={form.processing_charges} onChange={(e) => setForm({ ...form, processing_charges: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm" />
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Loan Type</label>
              <select value={form.loan_type} onChange={(e) => setForm({ ...form, loan_type: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm">
                <option>Kisan Credit Card (KCC)</option>
                <option>Agricultural Equipment Loan</option>
                <option>SHG / Cooperative Loan</option>
                <option>Gold Secured Loan</option>
                <option>Personal / Emergency Loan</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-bold text-gray-700">Repayment Frequency</label>
              <select value={form.repayment_frequency} onChange={(e) => setForm({ ...form, repayment_frequency: e.target.value })} className="w-full mt-1 px-3 py-2 rounded-xl border text-sm">
                <option value="monthly">Monthly</option>
                <option value="weekly">Weekly</option>
                <option value="quarterly">Quarterly</option>
                <option value="seasonal">Seasonal (6-Month)</option>
              </select>
            </div>
          </div>

          <div className="flex flex-wrap gap-2.5 pt-2">
            <button type="submit" className="flex-1 py-2.5 rounded-xl bg-[#145A43] text-white font-bold text-sm">
              Calculate EMI
            </button>
            <button type="button" onClick={() => handleCalculate(null, true)} className="px-4 py-2.5 rounded-xl bg-[#E9F5EF] text-[#145A43] font-bold text-sm">
              Save Record
            </button>
          </div>
        </form>

        <div className="lg:col-span-7 card-surface bg-white rounded-2xl p-5 border space-y-4">
          {result && (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-3.5 rounded-xl bg-[#E9F5EF]">
                  <div className="text-xs text-[#145A43] font-bold">Est. Monthly EMI</div>
                  <div className="text-xl font-extrabold text-[#145A43]">₹{result.estimated_emi.toLocaleString("en-IN")}</div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#F4F6F5]">
                  <div className="text-xs text-gray-600 font-bold">Total Interest</div>
                  <div className="text-xl font-extrabold text-[#19324D]">₹{result.total_interest.toLocaleString("en-IN")}</div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#F4F6F5]">
                  <div className="text-xs text-gray-600 font-bold">Total Repayment</div>
                  <div className="text-xl font-extrabold text-[#19324D]">₹{result.total_repayment.toLocaleString("en-IN")}</div>
                </div>
                <div className="p-3.5 rounded-xl bg-[#FFF9EF] border border-[#E9A23B]/40">
                  <div className="text-xs text-[#19324D] font-bold">Total Cost (+Fees)</div>
                  <div className="text-xl font-extrabold text-[#145A43]">₹{result.total_borrowing_cost.toLocaleString("en-IN")}</div>
                </div>
              </div>

              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={[
                        { name: "Principal", value: result.principal },
                        { name: "Total Interest", value: result.total_interest },
                        { name: "Processing Charges", value: result.processing_charges },
                      ]}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={75}
                      label
                    >
                      <Cell fill="#218C68" />
                      <Cell fill="#E9A23B" />
                      <Cell fill="#19324D" />
                    </Pie>
                    <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="p-3 rounded-xl bg-[#FFF9EF] text-xs text-[#19324D] flex items-start gap-2">
                <AlertTriangle className="w-4 h-4 text-[#E9A23B] shrink-0 mt-0.5" />
                <span>{result.disclaimer}</span>
              </div>
            </>
          )}
        </div>
      </div>

      {/* 3-Offer Loan Comparison */}
      <form onSubmit={handleCompare} className="card-surface bg-white rounded-2xl p-5 border space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Scale className="w-5 h-5 text-[#145A43]" />
            <h3 className="font-extrabold text-lg text-[#19324D]">Compare Up to 3 Hypothetical Loan Offers</h3>
          </div>
          <button type="submit" className="px-4 py-2 rounded-xl bg-[#145A43] text-white font-bold text-xs">
            Compare Offers
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
          {offers.map((o, idx) => (
            <div key={idx} className="p-4 rounded-xl bg-[#F4F6F5] space-y-2 text-xs">
              <input
                type="text"
                value={o.lender_label}
                onChange={(e) => {
                  const copy = [...offers];
                  copy[idx].lender_label = e.target.value;
                  setOffers(copy);
                }}
                className="w-full px-2.5 py-1.5 rounded-lg border bg-white font-bold"
              />
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-[11px] text-gray-600">Amount ₹</label>
                  <input type="number" min="100" value={o.principal} onChange={(e) => { const c = [...offers]; c[idx].principal = e.target.value; setOffers(c); }} className="w-full px-2 py-1.5 rounded-lg border bg-white" />
                </div>
                <div>
                  <label className="text-[11px] text-gray-600">Rate %/yr</label>
                  <input type="number" min="0" step="0.5" value={o.annual_interest_rate} onChange={(e) => { const c = [...offers]; c[idx].annual_interest_rate = e.target.value; setOffers(c); }} className="w-full px-2 py-1.5 rounded-lg border bg-white" />
                </div>
                <div>
                  <label className="text-[11px] text-gray-600">Months</label>
                  <input type="number" min="1" value={o.tenure_months} onChange={(e) => { const c = [...offers]; c[idx].tenure_months = e.target.value; setOffers(c); }} className="w-full px-2 py-1.5 rounded-lg border bg-white" />
                </div>
                <div>
                  <label className="text-[11px] text-gray-600">Fees ₹</label>
                  <input type="number" min="0" value={o.processing_charges} onChange={(e) => { const c = [...offers]; c[idx].processing_charges = e.target.value; setOffers(c); }} className="w-full px-2 py-1.5 rounded-lg border bg-white" />
                </div>
              </div>
            </div>
          ))}
        </div>

        {comparison && (
          <div className="space-y-4 pt-2">
            <div className="p-4 rounded-xl bg-[#E9F5EF] border border-[#218C68]/30 text-sm text-[#19324D]">
              <strong>Comparison Insight:</strong> {comparison.explanation}
            </div>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={comparison.offers}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="lender_label" />
                  <YAxis />
                  <Tooltip formatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`} />
                  <Legend />
                  <Bar dataKey="estimated_emi" name="Monthly EMI" fill="#218C68" />
                  <Bar dataKey="total_interest" name="Total Interest" fill="#E9A23B" />
                  <Bar dataKey="total_borrowing_cost" name="Total Borrowing Cost" fill="#19324D" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </form>

      {/* Loan Education Cards & Saved Loans */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface bg-white rounded-2xl p-5 border space-y-2.5 text-xs">
          <h3 className="font-extrabold text-base text-[#19324D] flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-[#218C68]" />
            <span>Loan Basics & Documentation Checklist</span>
          </h3>
          <p><strong>Secured vs Unsecured:</strong> Secured loans (gold, land, tractor) usually have lower interest than unsecured loans.</p>
          <p><strong>Fixed vs Floating Rate:</strong> Fixed rates stay constant; floating rates move with RBI/bank benchmarks.</p>
          <p><strong>Delayed Repayment Risk:</strong> Late EMIs add penalty interest, hurt future formal borrowing, and increase stress—talk to your bank early if crop income is delayed.</p>
          <p><strong>Documents to Check:</strong> Sanction letter showing annual interest rate, repayment schedule, processing fee receipt, and zero blank signed papers.</p>
        </div>

        <div className="card-surface bg-white rounded-2xl p-5 border">
          <h3 className="font-extrabold text-base text-[#19324D] mb-3">Saved Loan Estimates ({savedLoans.length})</h3>
          <div className="space-y-2 max-h-52 overflow-y-auto">
            {savedLoans.length === 0 ? (
              <p className="text-xs text-gray-500">Click "Save Record" above to track a loan estimate here.</p>
            ) : (
              savedLoans.map((l) => (
                <div key={l.id} className="p-3 rounded-xl bg-[#F4F6F5] flex items-center justify-between text-xs">
                  <div>
                    <div className="font-bold text-[#19324D]">{l.lender_label} ({l.loan_type})</div>
                    <div className="text-gray-600">₹{l.principal.toLocaleString("en-IN")} @ {l.annual_interest_rate}% • {l.tenure_months}m • EMI ₹{l.estimated_emi.toLocaleString("en-IN")}</div>
                  </div>
                  <button type="button" onClick={async () => { await api.deleteLoan(l.id); loadLoans(); }} className="p-1 text-gray-400 hover:text-red-600">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
