import sys
from datetime import date
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from calculations.engine import (
    calculate_budget_summary,
    calculate_financial_health_score,
    calculate_loan_emi,
    calculate_savings_goal,
    calculate_seasonal_cashflow,
    classify_learning_level,
    compare_loans,
    run_futureshock_simulation,
)


def test_budget_calculations():
    incomes = [
        {"income_group": "agricultural", "amount": 5000, "budget_mode": "monthly"},
        {"income_group": "non_agricultural", "amount": 10000, "budget_mode": "monthly"},
    ]
    expenses = [
        {"expense_group": "household", "amount": 6000, "budget_mode": "monthly", "category": "Food"},
        {"expense_group": "agricultural", "amount": 2000, "budget_mode": "monthly", "category": "Seeds"},
        {"expense_group": "loan", "amount": 1000, "budget_mode": "monthly", "category": "Existing loan repayments"},
    ]
    res = calculate_budget_summary(incomes, expenses, "monthly")
    assert res["total_income"] == 15000.0
    assert res["total_expenses"] == 9000.0
    assert res["remaining_balance"] == 6000.0
    assert res["savings_percentage"] == 40.0


def test_budget_zero_income():
    res = calculate_budget_summary([], [{"expense_group": "household", "amount": 1000, "budget_mode": "monthly", "category": "Food"}], "monthly")
    assert res["total_income"] == 0.0
    assert res["savings_percentage"] == 0.0
    assert res["remaining_balance"] == -1000.0


def test_seasonal_cashflow_waiting_period():
    ag_records = [
        {"crop_name": "Paddy", "sowing_month": 6, "harvest_month": 10, "pre_harvest_cost": 12000, "expected_harvest_income": 40000, "waiting_months": 4}
    ]
    cf = calculate_seasonal_cashflow(ag_records, monthly_non_ag_income=3000, monthly_household_expense=4000, starting_cash=10000)
    assert len(cf["monthly_timeline"]) == 12
    assert cf["monthly_timeline"][9]["inflow"] == 43000.0  # October harvest spike


def test_savings_goal_calculations():
    res = calculate_savings_goal(
        target_amount=12000,
        current_saved_amount=3000,
        target_date_str="2027-06-01",
        saving_frequency="monthly",
        today_date=date(2026, 12, 1),
    )
    assert res["remaining_amount"] == 9000.0
    assert res["progress_percentage"] == 25.0
    assert res["required_monthly_savings"] > 0
    assert res["required_weekly_savings"] > 0


def test_emi_standard_and_zero_interest():
    std = calculate_loan_emi(principal=50000, annual_interest_rate=12.0, tenure_months=12, processing_charges=500)
    # Standard formula check: ~4442.44
    assert 4440 <= std["estimated_emi"] <= 4445
    assert std["total_borrowing_cost"] == pytest.approx(std["total_repayment"] + 500, rel=1e-3)

    zero = calculate_loan_emi(principal=12000, annual_interest_rate=0.0, tenure_months=12, processing_charges=0)
    assert zero["estimated_emi"] == 1000.0
    assert zero["total_interest"] == 0.0


def test_loan_comparison():
    comp = compare_loans([
        {"lender_label": "Bank A", "principal": 50000, "annual_interest_rate": 9.0, "tenure_months": 12, "processing_charges": 200},
        {"lender_label": "Private B", "principal": 50000, "annual_interest_rate": 24.0, "tenure_months": 12, "processing_charges": 1000},
    ])
    assert comp["lowest_total_cost_label"] == "Bank A"
    assert comp["cost_difference"] > 0


def test_health_score_bounds():
    health = calculate_financial_health_score(12000, 60000, 8000, 15000, 1000, 20000, 18000, 80, True)
    assert 0 <= health["overall_score"] <= 100
    assert "NOT an official credit score" in health["disclaimer"]


def test_all_six_simulations():
    for key in [
        "delayed_crop_income",
        "unexpected_medical_expense",
        "increased_farming_costs",
        "loan_repayment_difficulty",
        "seasonal_income_planning",
        "expenses_exceed_income",
    ]:
        out = run_futureshock_simulation(key, {})
        assert 0 <= out["planning_score"] <= 100
        assert len(out["chart_data"]) >= 2


def test_learning_level_classification():
    assert classify_learning_level("I am completely new to financial concepts.", "Primary education", "Farmer") == "Beginner"
    assert classify_learning_level("I understand banking, savings and loans.", "Secondary education", "Farmer") == "Intermediate"
    assert classify_learning_level("I have good financial knowledge.", "Graduate", "Small business owner") == "Advanced"
