from __future__ import annotations

import math
from datetime import date, timedelta
from typing import Any, Dict, List


def classify_learning_level(
    financial_awareness: str, education_level: str, background: str
) -> str:
    """Classify user into Beginner, Intermediate, or Advanced based on onboarding answers."""
    awareness_lower = (financial_awareness or "").lower()
    if "good financial knowledge" in awareness_lower:
        return "Advanced"
    if "understand banking, savings and loans" in awareness_lower:
        return "Intermediate"
    if "few financial concepts" in awareness_lower:
        if education_level in {"Graduate", "Postgraduate"}:
            return "Intermediate"
        return "Beginner"
    return "Beginner"


def calculate_budget_summary(
    incomes: List[Dict[str, Any]],
    expenses: List[Dict[str, Any]],
    budget_mode: str = "all",
) -> Dict[str, Any]:
    """Compute agricultural vs household income, expense breakdown, savings rate & recommendations."""
    filtered_incomes = [
        i for i in incomes if budget_mode == "all" or i.get("budget_mode") == budget_mode
    ]
    filtered_expenses = [
        e for e in expenses if budget_mode == "all" or e.get("budget_mode") == budget_mode
    ]

    ag_income = sum(
        float(i["amount"]) for i in filtered_incomes if i["income_group"] == "agricultural"
    )
    non_ag_income = sum(
        float(i["amount"]) for i in filtered_incomes if i["income_group"] == "non_agricultural"
    )
    total_income = round(ag_income + non_ag_income, 2)

    household_exp = sum(
        float(e["amount"]) for e in filtered_expenses if e["expense_group"] == "household"
    )
    ag_exp = sum(
        float(e["amount"]) for e in filtered_expenses if e["expense_group"] == "agricultural"
    )
    loan_exp = sum(
        float(e["amount"]) for e in filtered_expenses if e["expense_group"] == "loan"
    )
    total_expenses = round(household_exp + ag_exp + loan_exp, 2)

    remaining_balance = round(total_income - total_expenses, 2)
    savings_amount = max(0.0, remaining_balance)
    savings_percentage = (
        round((savings_amount / total_income) * 100.0, 2) if total_income > 0 else 0.0
    )

    # Category totals for chart and high-expenditure detection
    category_totals: Dict[str, float] = {}
    for e in filtered_expenses:
        cat = e["category"]
        category_totals[cat] = round(category_totals.get(cat, 0.0) + float(e["amount"]), 2)

    sorted_cats = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)
    high_expenditure = [
        {
            "category": cat,
            "amount": amt,
            "share_percent": round((amt / total_expenses) * 100.0, 1)
            if total_expenses > 0
            else 0.0,
        }
        for cat, amt in sorted_cats[:3]
    ]

    # Achievable savings target suggestion (10%-20% rule adjusted for surplus)
    if total_income <= 0:
        suggested_target = 0.0
    elif remaining_balance >= total_income * 0.20:
        suggested_target = round(total_income * 0.20, 2)
    elif remaining_balance > 0:
        suggested_target = round(remaining_balance * 0.75, 2)
    else:
        suggested_target = round(total_income * 0.05, 2)

    return {
        "budget_mode": budget_mode,
        "agricultural_income": round(ag_income, 2),
        "non_agricultural_income": round(non_ag_income, 2),
        "total_income": total_income,
        "household_expenses": round(household_exp, 2),
        "agricultural_expenses": round(ag_exp, 2),
        "loan_obligations": round(loan_exp, 2),
        "total_expenses": total_expenses,
        "remaining_balance": remaining_balance,
        "savings_percentage": savings_percentage,
        "suggested_savings_target": suggested_target,
        "high_expenditure_categories": high_expenditure,
        "category_breakdown": [
            {"category": k, "amount": v} for k, v in sorted_cats
        ],
        "is_estimate": True,
    }


def calculate_seasonal_cashflow(
    ag_records: List[Dict[str, Any]],
    monthly_non_ag_income: float,
    monthly_household_expense: float,
    starting_cash: float = 0.0,
) -> Dict[str, Any]:
    """Model 12-month cash availability during pre-harvest waiting periods and harvest spikes."""
    month_names = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    monthly_flow = []
    running_balance = float(starting_cash)
    deficit_months = []

    for m in range(1, 13):
        inflow = float(monthly_non_ag_income)
        outflow = float(monthly_household_expense)
        events = []

        for rec in ag_records:
            sow = int(rec["sowing_month"])
            harv = int(rec["harvest_month"])
            wait = max(1, int(rec.get("waiting_months", 4)))
            pre_cost = float(rec.get("pre_harvest_cost", 0.0))
            harv_inc = float(rec.get("expected_harvest_income", 0.0))

            # Distribute pre-harvest cost across sowing -> harvest-1 window
            active_cost_months = [(sow + i - 1) % 12 + 1 for i in range(wait)]
            if m in active_cost_months and pre_cost > 0:
                slice_cost = pre_cost / len(active_cost_months)
                outflow += slice_cost
                events.append(f"{rec['crop_name']} input cost")
            if m == harv and harv_inc > 0:
                inflow += harv_inc
                events.append(f"{rec['crop_name']} harvest income")

        net = round(inflow - outflow, 2)
        running_balance = round(running_balance + net, 2)
        if running_balance < 0:
            deficit_months.append(month_names[m - 1])

        monthly_flow.append(
            {
                "month_index": m,
                "month": month_names[m - 1],
                "inflow": round(inflow, 2),
                "outflow": round(outflow, 2),
                "net": net,
                "projected_balance": running_balance,
                "events": events,
            }
        )

    min_balance = min((item["projected_balance"] for item in monthly_flow), default=0.0)
    recommended_buffer = round(abs(min_balance), 2) if min_balance < 0 else round(monthly_household_expense * 1.5, 2)

    return {
        "monthly_timeline": monthly_flow,
        "deficit_months": deficit_months,
        "lowest_projected_balance": round(min_balance, 2),
        "recommended_waiting_period_buffer": recommended_buffer,
        "is_estimate": True,
    }


def calculate_savings_goal(
    target_amount: float,
    current_saved_amount: float,
    target_date_str: str,
    saving_frequency: str = "monthly",
    today_date: date | None = None,
) -> Dict[str, Any]:
    """Calculate remaining amount, required monthly/weekly saving, progress %, and estimated completion."""
    today = today_date or date.today()
    target_dt = date.fromisoformat(target_date_str)

    remaining_amount = max(0.0, round(float(target_amount) - float(current_saved_amount), 2))
    days_left = max(1, (target_dt - today).days)
    remaining_months = max(1.0, round(days_left / 30.4375, 2))
    remaining_weeks = max(1.0, round(days_left / 7.0, 2))

    required_monthly = round(remaining_amount / remaining_months, 2)
    required_weekly = round(remaining_amount / remaining_weeks, 2)
    progress_percentage = (
        min(100.0, round((float(current_saved_amount) / float(target_amount)) * 100.0, 2))
        if target_amount > 0
        else 0.0
    )

    if remaining_amount == 0:
        estimated_completion_date = today.isoformat()
    else:
        estimated_completion_date = (today + timedelta(days=days_left)).isoformat()

    return {
        "remaining_amount": remaining_amount,
        "remaining_months": remaining_months,
        "remaining_weeks": remaining_weeks,
        "required_monthly_savings": required_monthly,
        "required_weekly_savings": required_weekly,
        "progress_percentage": progress_percentage,
        "estimated_completion_date": estimated_completion_date,
        "saving_frequency": saving_frequency,
        "is_estimate": True,
    }


def calculate_loan_emi(
    principal: float,
    annual_interest_rate: float,
    tenure_months: int,
    processing_charges: float = 0.0,
    repayment_frequency: str = "monthly",
) -> Dict[str, Any]:
    """Standard reducing-balance EMI calculator with zero-interest handling and total borrowing cost."""
    p = float(principal)
    rate_annual = float(annual_interest_rate)
    n = int(tenure_months)
    charges = float(processing_charges)

    if p <= 0 or n <= 0:
        raise ValueError("Principal and tenure must be greater than zero.")
    if rate_annual < 0 or charges < 0:
        raise ValueError("Interest rate and processing charges cannot be negative.")

    r_monthly = (rate_annual / 12.0) / 100.0

    if r_monthly == 0:
        monthly_emi = p / n
    else:
        factor = math.pow(1.0 + r_monthly, n)
        monthly_emi = (p * r_monthly * factor) / (factor - 1.0)

    total_installments_paid = monthly_emi * n
    total_interest = max(0.0, total_installments_paid - p)
    total_borrowing_cost = total_installments_paid + charges

    # Convert EMI to requested display frequency estimate
    if repayment_frequency == "weekly":
        periodic_payment = (monthly_emi * 12.0) / 52.0
    elif repayment_frequency == "quarterly":
        periodic_payment = monthly_emi * 3.0
    elif repayment_frequency == "seasonal":
        periodic_payment = monthly_emi * 6.0
    else:
        periodic_payment = monthly_emi

    # Generate concise amortization yearly/milestone summary for charting
    balance = p
    schedule = []
    for month in range(1, n + 1):
        interest_part = balance * r_monthly
        principal_part = min(balance, monthly_emi - interest_part)
        balance = max(0.0, balance - principal_part)
        if month == 1 or month == n or month % max(1, n // 6) == 0:
            schedule.append(
                {
                    "month": month,
                    "principal_paid": round(principal_part, 2),
                    "interest_paid": round(interest_part, 2),
                    "remaining_balance": round(balance, 2),
                }
            )

    return {
        "principal": round(p, 2),
        "annual_interest_rate": round(rate_annual, 2),
        "tenure_months": n,
        "processing_charges": round(charges, 2),
        "repayment_frequency": repayment_frequency,
        "estimated_emi": round(monthly_emi, 2),
        "periodic_installment": round(periodic_payment, 2),
        "total_interest": round(total_interest, 2),
        "total_repayment": round(total_installments_paid, 2),
        "total_borrowing_cost": round(total_borrowing_cost, 2),
        "schedule_preview": schedule,
        "disclaimer": "These figures are educational estimates. Actual EMI and fees depend on your lender's exact terms.",
    }


def compare_loans(offers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compare up to 3 loan offers and explain cost differences transparently."""
    results = []
    for idx, offer in enumerate(offers):
        calc = calculate_loan_emi(
            principal=offer["principal"],
            annual_interest_rate=offer["annual_interest_rate"],
            tenure_months=offer["tenure_months"],
            processing_charges=offer.get("processing_charges", 0.0),
            repayment_frequency=offer.get("repayment_frequency", "monthly"),
        )
        calc["lender_label"] = offer.get("lender_label", f"Offer {idx + 1}")
        calc["loan_type"] = offer.get("loan_type", "Loan")
        results.append(calc)

    lowest_cost = min(results, key=lambda x: x["total_borrowing_cost"])
    highest_cost = max(results, key=lambda x: x["total_borrowing_cost"])
    cost_difference = round(highest_cost["total_borrowing_cost"] - lowest_cost["total_borrowing_cost"], 2)

    explanation = (
        f"{lowest_cost['lender_label']} has the lowest estimated total borrowing cost "
        f"(₹{lowest_cost['total_borrowing_cost']:,.2f}), saving roughly ₹{cost_difference:,.2f} "
        f"compared to {highest_cost['lender_label']}. Differences arise from the interest rate, "
        f"repayment period (longer tenure lowers monthly EMI but increases total interest), and upfront processing fees."
    )

    return {
        "offers": results,
        "lowest_total_cost_label": lowest_cost["lender_label"],
        "cost_difference": cost_difference,
        "explanation": explanation,
        "disclaimer": "Comparison is for educational understanding only and is not a recommendation of any specific lender.",
    }


def calculate_financial_health_score(
    monthly_income: float,
    seasonal_ag_income: float,
    household_expenses: float,
    farming_expenses: float,
    existing_loans_monthly: float,
    current_savings: float,
    emergency_fund_amount: float,
    awareness_score_percent: float = 50.0,
    keeps_written_budget: bool = False,
) -> Dict[str, Any]:
    """Compute an educational financial health indicator (0-100) with transparent breakdown."""
    avg_monthly_ag = seasonal_ag_income / 6.0  # approx per month across 6-month season
    effective_monthly_income = max(0.0, monthly_income + avg_monthly_ag)
    effective_monthly_expenses = max(0.0, household_expenses + (farming_expenses / 6.0) + existing_loans_monthly)

    # 1. Savings Habits (0-20)
    if effective_monthly_income > 0:
        savings_ratio = current_savings / (effective_monthly_income * 3.0)
        savings_score = min(20, int(round(savings_ratio * 20)))
    else:
        savings_score = 10 if current_savings > 0 else 4

    # 2. Income & Expenditure Balance (0-25)
    if effective_monthly_income <= 0:
        balance_score = 8
    else:
        surplus_ratio = (effective_monthly_income - effective_monthly_expenses) / effective_monthly_income
        if surplus_ratio >= 0.25:
            balance_score = 25
        elif surplus_ratio >= 0.10:
            balance_score = 20
        elif surplus_ratio >= 0.0:
            balance_score = 14
        else:
            balance_score = max(3, int(round(12 + surplus_ratio * 20)))

    # 3. Debt Obligations (0-20)
    if effective_monthly_income <= 0:
        debt_score = 14 if existing_loans_monthly == 0 else 6
    else:
        dti = existing_loans_monthly / effective_monthly_income
        if dti == 0:
            debt_score = 20
        elif dti <= 0.20:
            debt_score = 17
        elif dti <= 0.35:
            debt_score = 12
        elif dti <= 0.50:
            debt_score = 7
        else:
            debt_score = 3

    # 4. Emergency Preparation (0-20)
    monthly_core_need = max(1000.0, household_expenses)
    months_covered = emergency_fund_amount / monthly_core_need
    if months_covered >= 3.0:
        emergency_score = 20
    elif months_covered >= 1.5:
        emergency_score = 14
    elif months_covered >= 0.5:
        emergency_score = 8
    else:
        emergency_score = 2

    # 5. Financial Awareness & Planning Habits (0-15)
    awareness_pts = int(round((min(100.0, max(0.0, awareness_score_percent)) / 100.0) * 11))
    habit_bonus = 4 if keeps_written_budget else 1
    awareness_score = min(15, awareness_pts + habit_bonus)

    total_score = max(0, min(100, savings_score + balance_score + debt_score + emergency_score + awareness_score))

    if total_score >= 70:
        status = "Good preparation"
    elif total_score >= 45:
        status = "Needs attention"
    else:
        status = "Requires improvement"

    attention_areas = []
    suggestions = []
    if emergency_score < 14:
        attention_areas.append("Emergency savings buffer is low compared to monthly household needs.")
        suggestions.append("Set aside a small fixed amount (even ₹100–₹300/week) into a dedicated emergency reserve.")
    if debt_score < 12:
        attention_areas.append("Loan repayment obligations take a large share of monthly income.")
        suggestions.append("Review interest rates with LoanLens and prioritise clearing high-cost informal loans first.")
    if balance_score < 15:
        attention_areas.append("Expenses are very close to or exceeding estimated income.")
        suggestions.append("Track daily household and farming inputs in Smart Budget to identify top 2 adjustable expenses.")
    if savings_score < 12:
        attention_areas.append("Regular savings balance is still building up.")
        suggestions.append("Use Savings Planner to automate a small goal aligned with harvest inflow.")
    if awareness_score < 10:
        attention_areas.append("Completing core financial lessons will strengthen decision confidence.")
        suggestions.append("Complete Learn Finance modules on Budgeting, Banking, and Fraud Safety.")

    if not suggestions:
        suggestions.append("Maintain your written seasonal budget and keep building a 3-to-6 month emergency reserve.")

    return {
        "overall_score": total_score,
        "overall_status": status,
        "component_scores": {
            "savings_habits": {"score": savings_score, "max": 20},
            "income_expenditure_balance": {"score": balance_score, "max": 25},
            "debt_obligations": {"score": debt_score, "max": 20},
            "emergency_preparation": {"score": emergency_score, "max": 20},
            "financial_awareness": {"score": awareness_score, "max": 15},
        },
        "attention_areas": attention_areas,
        "suggestions": suggestions,
        "explanation": (
            "Your DHANADISHA Financial Health Indicator (0–100) combines five educational pillars: "
            "Savings Habits (20 pts), Income & Expenditure Balance (25 pts), Debt Obligations (20 pts), "
            "Emergency Preparation (20 pts), and Financial Awareness (15 pts)."
        ),
        "disclaimer": (
            "This is an educational indicator for household planning only. It is NOT an official credit score, "
            "bank rating, or guarantee of financial well-being."
        ),
    }


def run_futureshock_simulation(scenario_key: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Execute one of the 6 FutureShock real-life rural financial scenarios."""
    if scenario_key == "delayed_crop_income":
        available_cash = max(0.0, float(inputs.get("available_cash", 18000)))
        delay_months = max(1, int(inputs.get("delay_months", 3)))
        household_alloc = max(0.0, float(inputs.get("household_allocation", 9000)))
        farming_alloc = max(0.0, float(inputs.get("farming_allocation", 5000)))
        savings_alloc = max(0.0, float(inputs.get("savings_allocation", 2000)))
        monthly_need = max(500.0, float(inputs.get("monthly_household_need", 4500)))

        total_allocated = household_alloc + farming_alloc + savings_alloc
        remaining = round(available_cash - total_allocated, 2)
        total_need_during_delay = monthly_need * delay_months
        coverage_ratio = min(1.0, (household_alloc + savings_alloc) / total_need_during_delay)

        score = 45
        if remaining >= 0:
            score += 25
        if household_alloc >= monthly_need * min(2, delay_months):
            score += 15
        if savings_alloc > 0:
            score += 15
        score = min(100, max(10, score))

        return {
            "scenario_key": scenario_key,
            "before_summary": {
                "available_cash": available_cash,
                "expected_delay_months": delay_months,
                "estimated_household_need": total_need_during_delay,
            },
            "after_summary": {
                "household_allocated": household_alloc,
                "farming_allocated": farming_alloc,
                "emergency_reserve_kept": savings_alloc,
                "remaining_unallocated_balance": remaining,
                "need_coverage_percent": round(coverage_ratio * 100, 1),
            },
            "chart_data": [
                {"name": "Available Cash", "before": available_cash, "after": max(0, remaining)},
                {"name": "Household Need", "before": total_need_during_delay, "after": household_alloc},
                {"name": "Farming Input", "before": farming_alloc, "after": farming_alloc},
                {"name": "Reserve Kept", "before": 0, "after": savings_alloc},
            ],
            "result_explanation": (
                f"With crop income delayed by {delay_months} months, you allocated ₹{total_allocated:,.0f} "
                f"from ₹{available_cash:,.0f}, leaving ₹{remaining:,.0f}."
                + (" Warning: your allocations exceed available cash!" if remaining < 0 else "")
            ),
            "alternatives": [
                "Prioritise essential food, health, and school costs before non-urgent purchases.",
                "Use dairy/poultry or short-term wage work to bridge the waiting months without high-interest borrowing.",
                "If credit is required, check KCC or bank credit rather than informal moneylenders.",
            ],
            "takeaway": "Always keep at least 1–2 months of essential household expenses liquid before committing every rupee to field inputs.",
            "planning_score": score,
        }

    if scenario_key == "unexpected_medical_expense":
        savings_avail = max(0.0, float(inputs.get("savings_available", 12000)))
        medical_bill = max(0.0, float(inputs.get("medical_bill", 15000)))
        use_savings = max(0.0, float(inputs.get("use_savings", 10000)))
        cut_discretionary = max(0.0, float(inputs.get("cut_discretionary", 2500)))
        short_term_loan = max(0.0, float(inputs.get("short_term_loan", 2500)))

        covered = use_savings + cut_discretionary + short_term_loan
        shortfall = round(max(0.0, medical_bill - covered), 2)
        remaining_savings = round(savings_avail - min(savings_avail, use_savings), 2)

        score = 40
        if shortfall == 0:
            score += 25
        if use_savings <= savings_avail:
            score += 15
        if short_term_loan <= medical_bill * 0.35:
            score += 20
        score = min(100, max(10, score))

        return {
            "scenario_key": scenario_key,
            "before_summary": {"savings_before": savings_avail, "medical_bill": medical_bill},
            "after_summary": {
                "total_arranged": covered,
                "shortfall": shortfall,
                "savings_after": remaining_savings,
                "debt_added": short_term_loan,
            },
            "chart_data": [
                {"name": "Savings", "before": savings_avail, "after": remaining_savings},
                {"name": "Medical Covered", "before": medical_bill, "after": covered},
                {"name": "New Debt", "before": 0, "after": short_term_loan},
            ],
            "result_explanation": (
                f"You arranged ₹{covered:,.0f} towards the ₹{medical_bill:,.0f} bill. "
                + (f"Shortfall remaining: ₹{shortfall:,.0f}." if shortfall > 0 else "The full bill is covered.")
            ),
            "alternatives": [
                "Check eligibility for government health coverage (e.g., Ayushman Bharat / state health schemes) before borrowing.",
                "Use dedicated emergency savings first, then trim non-essential spending, and borrow only the minimum gap.",
            ],
            "takeaway": "An emergency fund and health coverage protect your farming capital from sudden medical shocks.",
            "planning_score": score,
        }

    if scenario_key == "increased_farming_costs":
        base_budget = max(0.0, float(inputs.get("base_farming_budget", 25000)))
        expected_revenue = max(0.0, float(inputs.get("expected_revenue", 48000)))
        cost_increase_pct = max(0.0, float(inputs.get("cost_increase_percent", 20)))
        cost_reduction_action = max(0.0, float(inputs.get("input_optimization_saving", 2000)))

        new_cost = round(base_budget * (1 + cost_increase_pct / 100.0) - cost_reduction_action, 2)
        profit_before = round(expected_revenue - base_budget, 2)
        profit_after = round(expected_revenue - new_cost, 2)

        score = 50 + (25 if cost_reduction_action > 0 else 0) + (25 if profit_after > 0 else 5)
        return {
            "scenario_key": scenario_key,
            "before_summary": {"farming_cost": base_budget, "expected_profit": profit_before},
            "after_summary": {"revised_farming_cost": new_cost, "revised_profit": profit_after},
            "chart_data": [
                {"name": "Farming Cost", "before": base_budget, "after": new_cost},
                {"name": "Net Margin", "before": profit_before, "after": profit_after},
            ],
            "result_explanation": (
                f"A {cost_increase_pct:.0f}% input price rise shifts farming cost from ₹{base_budget:,.0f} "
                f"to ₹{new_cost:,.0f} (after ₹{cost_reduction_action:,.0f} efficiency savings). "
                f"Expected net margin changes from ₹{profit_before:,.0f} to ₹{profit_after:,.0f}."
            ),
            "alternatives": [
                "Use soil testing so fertiliser is applied only in required quantities.",
                "Purchase seeds or fertilisers collectively through an FPO or cooperative to reduce per-bag costs.",
            ],
            "takeaway": "Keeping a 10% input buffer in your seasonal budget stops input inflation from derailing household cashflow.",
            "planning_score": min(100, score),
        }

    if scenario_key == "loan_repayment_difficulty":
        monthly_income = max(0.0, float(inputs.get("monthly_income", 12000)))
        household_need = max(0.0, float(inputs.get("household_expense", 8500)))
        due_emi = max(0.0, float(inputs.get("due_emi", 5500)))
        expense_trim = max(0.0, float(inputs.get("expense_trim", 1500)))
        buffer_used = max(0.0, float(inputs.get("buffer_used", 1500)))

        before_gap = round(monthly_income - (household_need + due_emi), 2)
        after_gap = round((monthly_income + buffer_used) - ((household_need - expense_trim) + due_emi), 2)
        score = 45 + (30 if after_gap >= 0 else 10) + (25 if expense_trim > 0 else 5)

        return {
            "scenario_key": scenario_key,
            "before_summary": {"income": monthly_income, "total_outflow": household_need + due_emi, "balance": before_gap},
            "after_summary": {"resources_available": monthly_income + buffer_used, "adjusted_outflow": (household_need - expense_trim) + due_emi, "balance": after_gap},
            "chart_data": [
                {"name": "Monthly Surplus/Gap", "before": before_gap, "after": after_gap},
                {"name": "Household Spend", "before": household_need, "after": max(0, household_need - expense_trim)},
            ],
            "result_explanation": (
                f"Before adjustment, monthly balance was ₹{before_gap:,.0f}. By trimming ₹{expense_trim:,.0f} "
                f"and using ₹{buffer_used:,.0f} from reserves, post-EMI balance becomes ₹{after_gap:,.0f}."
            ),
            "alternatives": [
                "Contact your bank branch early—before the due date—to ask about restructuring or seasonal schedule alignment.",
                "Never take a high-interest informal loan just to pay an existing EMI; it creates a debt spiral.",
            ],
            "takeaway": "Early communication with your bank and matching EMI dates to harvest months prevents penalties.",
            "planning_score": min(100, score),
        }

    if scenario_key == "seasonal_income_planning":
        harvest_lump_sum = max(0.0, float(inputs.get("harvest_lump_sum", 120000)))
        months_to_stretch = max(1, min(12, int(inputs.get("months_to_stretch", 6))))
        next_season_seed_reserve = max(0.0, float(inputs.get("next_season_seed_reserve", 25000)))
        emergency_reserve = max(0.0, float(inputs.get("emergency_reserve", 15000)))

        remaining_for_living = max(0.0, harvest_lump_sum - next_season_seed_reserve - emergency_reserve)
        monthly_allowance = round(remaining_for_living / months_to_stretch, 2)
        score = 40
        if next_season_seed_reserve >= harvest_lump_sum * 0.15:
            score += 25
        if emergency_reserve >= harvest_lump_sum * 0.10:
            score += 20
        if monthly_allowance > 0:
            score += 15

        return {
            "scenario_key": scenario_key,
            "before_summary": {"lump_sum_at_harvest": harvest_lump_sum, "months_to_cover": months_to_stretch},
            "after_summary": {
                "next_crop_reserve": next_season_seed_reserve,
                "emergency_reserve": emergency_reserve,
                "monthly_household_allowance": monthly_allowance,
            },
            "chart_data": [
                {"name": "Total Harvest", "before": harvest_lump_sum, "after": remaining_for_living},
                {"name": "Crop Reserve", "before": 0, "after": next_season_seed_reserve},
                {"name": "Emergency Reserve", "before": 0, "after": emergency_reserve},
            ],
            "result_explanation": (
                f"After setting aside ₹{next_season_seed_reserve:,.0f} for next season's inputs and "
                f"₹{emergency_reserve:,.0f} for emergencies, your family can spend ₹{monthly_allowance:,.0f}/month "
                f"for {months_to_stretch} months without running out before the next harvest."
            ),
            "alternatives": [
                "Keep next season's input money and emergency money in a separate savings account so it is not spent accidentally.",
            ],
            "takeaway": "Divide lump-sum harvest money into three buckets on day one: Next Crop, Emergency, and Monthly Living.",
            "planning_score": min(100, score),
        }

    # Scenario 6: expenses_exceed_income
    monthly_income = max(0.0, float(inputs.get("monthly_income", 14000)))
    essential_spend = max(0.0, float(inputs.get("essential_spend", 11000)))
    discretionary_spend = max(0.0, float(inputs.get("discretionary_spend", 5500)))
    planned_reduction = max(0.0, float(inputs.get("planned_reduction", 3000)))
    extra_income = max(0.0, float(inputs.get("extra_income", 1000)))

    total_before = essential_spend + discretionary_spend
    balance_before = round(monthly_income - total_before, 2)
    total_after = max(0.0, total_before - planned_reduction)
    income_after = monthly_income + extra_income
    balance_after = round(income_after - total_after, 2)

    score = 45 + (35 if balance_after >= 0 else 10) + (20 if planned_reduction > 0 else 0)
    return {
        "scenario_key": scenario_key,
        "before_summary": {"income": monthly_income, "expenses": total_before, "balance": balance_before},
        "after_summary": {"income": income_after, "expenses": total_after, "balance": balance_after},
        "chart_data": [
            {"name": "Income", "before": monthly_income, "after": income_after},
            {"name": "Expenses", "before": total_before, "after": total_after},
            {"name": "Balance", "before": balance_before, "after": balance_after},
        ],
        "result_explanation": (
            f"Your monthly balance improves from ₹{balance_before:,.0f} to ₹{balance_after:,.0f} "
            f"by trimming ₹{planned_reduction:,.0f} in non-essential costs and adding ₹{extra_income:,.0f} side income."
        ),
        "alternatives": [
            "Separate 'Needs' (food, medicines, seeds) from 'Wants' before each market day.",
            "Track small daily cash spends in a notebook or Smart Budget—small leaks add up fast.",
        ],
        "takeaway": "Even small daily expense cuts plus supplementary income can turn a monthly deficit into steady savings.",
        "planning_score": min(100, score),
    }
