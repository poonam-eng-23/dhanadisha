import asyncio
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

import schemas
from database import Base, SessionLocal, engine
from main import health_check
from routers import (
    assessments,
    assistant,
    budget,
    calendar_reminders,
    fraud,
    learning,
    loans,
    profiles,
    savings,
    schemes,
    simulations,
)
from routers.deps import get_or_create_user
from services.seed import seed_database


@pytest.fixture(scope="module")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    try:
        yield db
    finally:
        db.close()


def test_health_and_demo_dashboard(db_session):
    assert health_check()["app"] == "DHANADISHA"
    demo_user = get_or_create_user(x_client_token="demo-household", client_token=None, db=db_session)
    dash = profiles.get_dashboard_summary(user=demo_user, db=db_session)
    assert dash["profile"]["is_demo"] is True
    assert dash["learning_progress"]["total_lessons"] >= 12
    assert dash["financial_overview"]["household_income"] > 0


def test_full_user_journey_db_persistence(db_session):
    token = "pytest-farmer-001"
    user = profiles.complete_onboarding(
        schemas.OnboardingPayload(
            client_token=token,
            display_name="Test Farmer",
            language_code="kn",
            learning_preference="Both",
            background="Farmer",
            education_level="Secondary education",
            financial_awareness="I know a few financial concepts.",
            monthly_household_income=10000,
            seasonal_agricultural_income=50000,
        ),
        db=db_session,
    )
    assert user["language_preference"]["language_code"] == "kn"
    user_obj = get_or_create_user(x_client_token=token, client_token=None, db=db_session)

    # Validation check: negative amount rejected
    with pytest.raises(ValueError):
        schemas.IncomeRecordPayload(title="Bad", income_group="agricultural", category="Crop sales", amount=-10)

    # Budget CRUD
    inc = budget.create_income(
        schemas.IncomeRecordPayload(title="Milk Sale", income_group="agricultural", category="Dairy income", amount=4000, budget_mode="monthly"),
        user=user_obj,
        db=db_session,
    )
    assert inc["amount"] == 4000
    exp = budget.create_expense(
        schemas.ExpenseRecordPayload(title="Seeds", expense_group="agricultural", category="Seeds", amount=1500, budget_mode="monthly"),
        user=user_obj,
        db=db_session,
    )
    assert exp["amount"] == 1500
    b_overview = budget.get_budget_overview(budget_mode="monthly", user=user_obj, db=db_session)
    assert b_overview["summary"]["remaining_balance"] == 2500.0

    # Savings goal + deposit
    goal = savings.create_goal(
        schemas.SavingsGoalPayload(goal_name="Seeds", target_amount=10000, current_saved_amount=2000, target_date="2027-06-01", saving_frequency="monthly"),
        user=user_obj,
        db=db_session,
    )
    updated_goal = savings.add_deposit(goal["id"], schemas.SavingsDepositPayload(amount=1000), user=user_obj, db=db_session)
    assert updated_goal["current_saved_amount"] == 3000.0

    # Loans & Comparison
    loan_res = loans.calculate_and_optionally_save_loan(
        schemas.LoanCalculatePayload(lender_label="KCC", loan_type="Crop Loan", principal=50000, annual_interest_rate=7.0, tenure_months=12, processing_charges=200, save_record=True),
        user=user_obj,
        db=db_session,
    )
    assert loan_res["saved_id"] is not None
    cmp_res = loans.compare_loan_offers(
        schemas.LoanComparePayload(
            offers=[
                schemas.LoanCalculatePayload(lender_label="Bank A", principal=50000, annual_interest_rate=9.0, tenure_months=12, processing_charges=200),
                schemas.LoanCalculatePayload(lender_label="Private B", principal=50000, annual_interest_rate=24.0, tenure_months=12, processing_charges=1000),
            ]
        )
    )
    assert cmp_res["lowest_total_cost_label"] == "Bank A"

    # Schemes & SchemeBridge
    sb = schemes.run_schemebridge(schemas.SchemeBridgePayload(state="Karnataka", occupation="Farmer", owns_or_cultivates_land=True))
    assert len(sb["matched_schemes"]) >= 3

    # FutureShock Simulation
    sim = simulations.run_simulation(
        schemas.SimulationRunPayload(scenario_key="delayed_crop_income", inputs={"available_cash": 18000, "delay_months": 3, "household_allocation": 9000, "farming_allocation": 5000, "savings_allocation": 2000}),
        user=user_obj,
        db=db_session,
    )
    assert sim["planning_score"] >= 50

    # FraudShield Analyzer & Quiz
    f_ana = fraud.analyze_message(schemas.FraudAnalyzePayload(message_text="Click http://bit.ly/fake and share OTP to avoid block"))
    assert f_ana["warning_count"] >= 2
    f_center = fraud.get_fraud_center(db=db_session)
    f_quiz = fraud.check_fraud_exercise(schemas.FraudQuizSubmitPayload(exercise_id=f_center["exercises"][0]["id"], selected_suspicious=True), db=db_session)
    assert f_quiz["is_correct"] is True

    # Learn Finance & Adaptive Remedial
    learn_data = learning.list_modules_and_progress(user=user_obj, db=db_session)
    first_lesson = learn_data["modules"][0]["lessons"][0]
    q_res = learning.submit_lesson_quiz(
        first_lesson["id"],
        schemas.QuizSubmitPayload(answers=[1 for _ in first_lesson["quiz_questions"]]),
        user=user_obj,
        db=db_session,
    )
    assert q_res["needs_remedial"] is True
    assert q_res["remedial_lesson"] is not None

    # Assessments & Health Check
    ass_list = assessments.get_assessment_overview(user=user_obj, db=db_session)
    q_ids = [q["id"] for q in ass_list["questions"][:4]]
    ass_sub = assessments.submit_assessment(
        schemas.AssessmentSubmitPayload(assessment_type="initial", answers={qid: 0 for qid in q_ids}),
        user=user_obj,
        db=db_session,
    )
    assert ass_sub["score_percent"] == 100.0
    hc = assessments.create_health_check(
        schemas.HealthCheckPayload(
            monthly_household_income=12000,
            seasonal_agricultural_income=60000,
            household_expenses=8000,
            farming_expenses=20000,
            current_savings=15000,
            emergency_fund_amount=10000,
        ),
        user=user_obj,
        db=db_session,
    )
    assert 0 <= hc["overall_score"] <= 100

    # Calendar reminder
    rem = calendar_reminders.create_reminder(
        schemas.ReminderPayload(title="Buy seeds", category="farming_expense", due_date="2027-05-01", amount=2000),
        user=user_obj,
        db=db_session,
    )
    toggled = calendar_reminders.toggle_reminder(rem["id"], user=user_obj, db=db_session)
    assert toggled["is_completed"] is True

    # Clean up test user
    del_res = profiles.delete_profile_data(user=user_obj, db=db_session)
    assert del_res["deleted"] is True
