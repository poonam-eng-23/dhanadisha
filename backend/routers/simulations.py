from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import run_futureshock_simulation
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/simulations", tags=["FutureShock"])

SCENARIOS_META = [
    {
        "scenario_key": "delayed_crop_income",
        "title_en": "Scenario 1: Delayed Crop Income",
        "title_kn": "ಸನ್ನಿವೇಶ 1: ತಡವಾದ ಬೆಳೆ ಆದಾಯ",
        "situation_en": "Rain delayed harvest and market sale by 3 months. You have ₹18,000 cash in hand—how will you allocate it across home food, farming inputs, and emergency reserves?",
        "situation_kn": "ಮಳೆಯಿಂದ ಬೆಳೆ ಮಾರಾಟ 3 ತಿಂಗಳು ತಡವಾಗಿದೆ. ಕೈಯಲ್ಲಿರುವ ₹18,000 ಹಣವನ್ನು ಮನೆ ಖರ್ಚು, ಕೃಷಿ ಮತ್ತು ತುರ್ತು ಉಳಿತಾಯಕ್ಕೆ ಹೇಗೆ ಹಂಚುತ್ತೀರಿ?",
        "default_inputs": {
            "available_cash": 18000,
            "delay_months": 3,
            "monthly_household_need": 4500,
            "household_allocation": 9000,
            "farming_allocation": 5000,
            "savings_allocation": 2000,
        },
    },
    {
        "scenario_key": "unexpected_medical_expense",
        "title_en": "Scenario 2: Unexpected Medical Expense",
        "title_kn": "ಸನ್ನಿವೇಶ 2: ಅನಿರೀಕ್ಷಿತ ಆಸ್ಪತ್ರೆ ವೆಚ್ಚ",
        "situation_en": "A family member suddenly needs hospital treatment costing ₹15,000. Plan how to meet the bill using savings, expense cuts, and minimal borrowing.",
        "situation_kn": "ಕುಟುಂಬದವರಿಗೆ ಅನಿರೀಕ್ಷಿತ ಆಸ್ಪತ್ರೆ ವೆಚ್ಚ ₹15,000 ಬಂದಿದೆ. ಉಳಿತಾಯ ಮತ್ತು ಖರ್ಚು ಕಡಿತದ ಮೂಲಕ ಇದನ್ನು ಹೇಗೆ ನಿಭಾಯಿಸುತ್ತೀರಿ?",
        "default_inputs": {
            "savings_available": 12000,
            "medical_bill": 15000,
            "use_savings": 10000,
            "cut_discretionary": 2500,
            "short_term_loan": 2500,
        },
    },
    {
        "scenario_key": "increased_farming_costs",
        "title_en": "Scenario 3: Increased Farming Costs",
        "title_kn": "ಸನ್ನಿವೇಶ 3: ಹೆಚ್ಚಿದ ಕೃಷಿ ವೆಚ್ಚ",
        "situation_en": "Seed and fertiliser prices jumped by 20% this season. See how input inflation affects crop margin and test FPO/soil-testing cost savings.",
        "situation_kn": "ಈ ಋತುವಿನಲ್ಲಿ ಬೀಜ ಮತ್ತು ಗೊಬ್ಬರದ ಬೆಲೆ 20% ಹೆಚ್ಚಾಗಿದೆ. ಇದು ಲಾಭದ ಮೇಲೆ ಹೇಗೆ ಪರಿಣಾಮ ಬೀರುತ್ತದೆ ಎಂದು ಪರೀಕ್ಷಿಸಿ.",
        "default_inputs": {
            "base_farming_budget": 25000,
            "expected_revenue": 48000,
            "cost_increase_percent": 20,
            "input_optimization_saving": 2500,
        },
    },
    {
        "scenario_key": "loan_repayment_difficulty",
        "title_en": "Scenario 4: Loan Repayment Difficulty",
        "title_kn": "ಸನ್ನಿವೇಶ 4: ಸಾಲ ಮರುಪಾವತಿ ಕಷ್ಟ",
        "situation_en": "Monthly income is ₹12,000 while home expenses (₹8,500) plus loan EMI (₹5,500) total ₹14,000. Practise balancing the shortfall responsibly.",
        "situation_kn": "ತಿಂಗಳ ಆದಾಯ ₹12,000 ಇದ್ದು, ಮನೆ ಖರ್ಚು ₹8,500 ಮತ್ತು EMI ₹5,500 ಇದೆ. ಕೊರತೆಯನ್ನು ಜವಾಬ್ದಾರಿಯಿಂದ ಹೇಗೆ ಸರಿಹೊಂದಿಸುತ್ತೀರಿ?",
        "default_inputs": {
            "monthly_income": 12000,
            "household_expense": 8500,
            "due_emi": 5500,
            "expense_trim": 1500,
            "buffer_used": 1500,
        },
    },
    {
        "scenario_key": "seasonal_income_planning",
        "title_en": "Scenario 5: Seasonal Income Planning",
        "title_kn": "ಸನ್ನಿವೇಶ 5: ಋತುಮಾನದ ಆದಾಯ ಯೋಜನೆ",
        "situation_en": "You received ₹1,20,000 lump sum at harvest and must stretch it for 6 months until the next crop. Allocate reserves first.",
        "situation_kn": "ಸುಗ್ಗಿಯಲ್ಲಿ ₹1,20,000 ಬಂದಿದ್ದು ಮುಂದಿನ 6 ತಿಂಗಳು ನಡೆಸಬೇಕು. ಮೊದಲು ಮುಂದಿನ ಬೆಳೆ ಮತ್ತು ತುರ್ತು ನಿಧಿ ಹಂಚಿಕೆ ಮಾಡಿ.",
        "default_inputs": {
            "harvest_lump_sum": 120000,
            "months_to_stretch": 6,
            "next_season_seed_reserve": 25000,
            "emergency_reserve": 15000,
        },
    },
    {
        "scenario_key": "expenses_exceed_income",
        "title_en": "Scenario 6: Expenses Exceed Income",
        "title_kn": "ಸನ್ನಿವೇಶ 6: ಆದಾಯಕ್ಕಿಂತ ಹೆಚ್ಚು ಖರ್ಚು",
        "situation_en": "Household spending (₹16,500) is higher than monthly income (₹14,000). Practise cutting optional spends and adding side income.",
        "situation_kn": "ತಿಂಗಳ ಖರ್ಚು (₹16,500) ಆದಾಯಕ್ಕಿಂತ (₹14,000) ಹೆಚ್ಚಾಗಿದೆ. ಅನಗತ್ಯ ಖರ್ಚು ಕಡಿತಗೊಳಿಸಿ ಬಜೆಟ್ ಸರಿಪಡಿಸಿ.",
        "default_inputs": {
            "monthly_income": 14000,
            "essential_spend": 11000,
            "discretionary_spend": 5500,
            "planned_reduction": 3000,
            "extra_income": 1000,
        },
    },
]


@router.get("")
def get_simulations(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    attempts = (
        db.query(models.SimulationAttempt)
        .filter(models.SimulationAttempt.user_id == user.id)
        .order_by(models.SimulationAttempt.created_at.desc())
        .limit(15)
        .all()
    )
    return {
        "scenarios": SCENARIOS_META,
        "history": [
            {
                "id": a.id,
                "scenario_key": a.scenario_key,
                "scenario_title": a.scenario_title,
                "planning_score": a.planning_score,
                "outcome": a.outcome,
                "created_at": a.created_at.isoformat(),
            }
            for a in attempts
        ],
    }


@router.post("/run")
def run_simulation(
    payload: schemas.SimulationRunPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    result = run_futureshock_simulation(payload.scenario_key, payload.inputs)
    meta = next((s for s in SCENARIOS_META if s["scenario_key"] == payload.scenario_key), None)
    attempt = models.SimulationAttempt(
        user_id=user.id,
        scenario_key=payload.scenario_key,
        scenario_title=meta["title_en"] if meta else payload.scenario_key,
        inputs=payload.inputs,
        outcome=result,
        planning_score=result["planning_score"],
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return {**result, "attempt_id": attempt.id}
