from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import (
    calculate_budget_summary,
    calculate_financial_health_score,
    classify_learning_level,
)
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/profile", tags=["Profile & Dashboard"])

DAILY_TIPS = [
    {
        "en": "Separate farm input money from kitchen money as soon as harvest cash arrives.",
        "kn": "ಸುಗ್ಗಿಯ ಹಣ ಬಂದ ತಕ್ಷಣ ಕೃಷಿ ಬೀಜದ ಹಣವನ್ನು ಮನೆ ಖರ್ಚಿನ ಹಣದಿಂದ ಬೇರ್ಪಡಿಸಿ ಇಡಿ.",
    },
    {
        "en": "Never enter your UPI PIN to RECEIVE money—your PIN is only for sending money.",
        "kn": "ಹಣ ಪಡೆಯಲು ಎಂದಿಗೂ UPI PIN ಹಾಕಬೇಡಿ—ಹಣ ಕಳುಹಿಸಲು ಮಾತ್ರ PIN ಬಳಸಬೇಕು.",
    },
    {
        "en": "Saving even ₹150 every week builds ₹7,800 in one year for family emergencies.",
        "kn": "ಪ್ರತಿ ವಾರ ಕೇವಲ ₹150 ಉಳಿಸಿದರೂ ವರ್ಷಕ್ಕೆ ₹7,800 ತುರ್ತು ನಿಧಿ ಸಿದ್ಧವಾಗುತ್ತದೆ.",
    },
    {
        "en": "Multiply a monthly loan interest rate by 12 to see the true yearly cost before borrowing.",
        "kn": "ಸಾಲ ಪಡೆಯುವ ಮುನ್ನ ತಿಂಗಳ ಬಡ್ಡಿ ದರವನ್ನು 12 ರಿಂದ ಗುಣಿಸಿ ವಾರ್ಷಿಕ ವೆಚ್ಚ ತಿಳಿಯಿರಿ.",
    },
]


def _serialize_user(user: models.User) -> dict:
    hp = user.household_profile
    lp = user.language_preference
    fp = user.financial_profile
    return {
        "id": user.id,
        "client_token": user.client_token,
        "display_name": user.display_name,
        "is_demo": user.is_demo,
        "onboarding_completed": user.onboarding_completed,
        "learning_level": user.learning_level,
        "learning_preference": user.learning_preference,
        "background": user.background,
        "education_level": user.education_level,
        "financial_awareness": user.financial_awareness,
        "streak_days": user.streak_days,
        "household_profile": {
            "household_name": hp.household_name if hp else "My Household",
            "state": hp.state if hp else "Karnataka",
            "district": hp.district if hp else "",
            "household_members": hp.household_members if hp else 4,
            "farming_category": hp.farming_category if hp else "Small & Marginal Farmer",
            "land_acres": hp.land_acres if hp else 2.0,
            "primary_crops": hp.primary_crops if hp else "",
        },
        "language_preference": {
            "language_code": lp.language_code if lp else "en",
            "text_size": lp.text_size if lp else "medium",
            "high_contrast": lp.high_contrast if lp else False,
            "explanation_mode": lp.explanation_mode if lp else "simple",
            "audio_enabled": lp.audio_enabled if lp else True,
        },
        "financial_profile": {
            "monthly_household_income": fp.monthly_household_income if fp else 0.0,
            "seasonal_agricultural_income": fp.seasonal_agricultural_income if fp else 0.0,
            "farming_expenses": fp.farming_expenses if fp else 0.0,
            "household_expenses": fp.household_expenses if fp else 0.0,
            "existing_loans": fp.existing_loans if fp else 0.0,
            "current_savings": fp.current_savings if fp else 0.0,
            "emergency_savings_available": fp.emergency_savings_available if fp else False,
            "emergency_fund_amount": fp.emergency_fund_amount if fp else 0.0,
            "skipped_sensitive": fp.skipped_sensitive if fp else False,
        },
    }


@router.get("")
def get_profile(user: models.User = Depends(get_or_create_user)):
    return _serialize_user(user)


@router.post("/onboarding")
def complete_onboarding(payload: schemas.OnboardingPayload, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.client_token == payload.client_token).first()
    if not user:
        user = models.User(client_token=payload.client_token)
        db.add(user)
        db.flush()

    level = classify_learning_level(
        payload.financial_awareness, payload.education_level, payload.background
    )
    user.display_name = payload.display_name
    user.onboarding_completed = True
    user.learning_level = level
    user.learning_preference = payload.learning_preference
    user.background = payload.background
    user.education_level = payload.education_level
    user.financial_awareness = payload.financial_awareness

    hp = user.household_profile or models.HouseholdProfile(user_id=user.id)
    hp.household_name = payload.household_name
    hp.state = payload.state
    hp.district = payload.district
    hp.household_members = payload.household_members
    hp.farming_category = payload.farming_category
    hp.land_acres = payload.land_acres
    hp.primary_crops = payload.primary_crops
    db.add(hp)

    lp = user.language_preference or models.LanguagePreference(user_id=user.id)
    lp.language_code = payload.language_code
    lp.audio_enabled = payload.learning_preference in ("Audio", "Both")
    db.add(lp)

    fp = user.financial_profile or models.FinancialProfile(user_id=user.id)
    if not payload.skipped_sensitive:
        fp.monthly_household_income = payload.monthly_household_income
        fp.seasonal_agricultural_income = payload.seasonal_agricultural_income
        fp.farming_expenses = payload.farming_expenses
        fp.household_expenses = payload.household_expenses
        fp.existing_loans = payload.existing_loans
        fp.current_savings = payload.current_savings
        fp.emergency_savings_available = payload.emergency_savings_available
        fp.emergency_fund_amount = payload.emergency_fund_amount
    fp.skipped_sensitive = payload.skipped_sensitive
    db.add(fp)

    db.commit()
    db.refresh(user)
    return _serialize_user(user)


@router.put("")
def update_profile(
    payload: schemas.ProfileUpdatePayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    if payload.display_name is not None:
        user.display_name = payload.display_name
    if payload.learning_preference is not None:
        user.learning_preference = payload.learning_preference
    if payload.background is not None:
        user.background = payload.background
    if payload.education_level is not None:
        user.education_level = payload.education_level
    if payload.financial_awareness is not None:
        user.financial_awareness = payload.financial_awareness
        user.learning_level = classify_learning_level(
            user.financial_awareness, user.education_level, user.background
        )
    if payload.learning_level is not None:
        user.learning_level = payload.learning_level

    hp = user.household_profile
    if hp:
        for field in (
            "household_name",
            "state",
            "district",
            "household_members",
            "farming_category",
            "land_acres",
            "primary_crops",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(hp, field, val)

    fp = user.financial_profile
    if fp:
        for field in (
            "monthly_household_income",
            "seasonal_agricultural_income",
            "farming_expenses",
            "household_expenses",
            "existing_loans",
            "current_savings",
            "emergency_savings_available",
            "emergency_fund_amount",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(fp, field, val)
                fp.skipped_sensitive = False

    db.commit()
    db.refresh(user)
    return _serialize_user(user)


@router.put("/language")
def update_language_preferences(
    payload: schemas.LanguagePreferencePayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    lp = user.language_preference or models.LanguagePreference(user_id=user.id)
    for field in ("language_code", "text_size", "high_contrast", "explanation_mode", "audio_enabled"):
        val = getattr(payload, field)
        if val is not None:
            setattr(lp, field, val)
    db.add(lp)
    db.commit()
    db.refresh(lp)
    return {
        "language_code": lp.language_code,
        "text_size": lp.text_size,
        "high_contrast": lp.high_contrast,
        "explanation_mode": lp.explanation_mode,
        "audio_enabled": lp.audio_enabled,
    }


@router.get("/dashboard")
def get_dashboard_summary(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    fp = user.financial_profile
    incomes = [
        {"income_group": i.income_group, "amount": i.amount, "budget_mode": i.budget_mode}
        for i in db.query(models.IncomeRecord).filter(models.IncomeRecord.user_id == user.id).all()
    ]
    expenses = [
        {"expense_group": e.expense_group, "amount": e.amount, "budget_mode": e.budget_mode, "category": e.category}
        for e in db.query(models.ExpenseRecord).filter(models.ExpenseRecord.user_id == user.id).all()
    ]
    monthly_budget = calculate_budget_summary(incomes, expenses, "monthly")

    # Combine recorded budget entries or financial profile baselines
    monthly_income = (
        monthly_budget["total_income"]
        if monthly_budget["total_income"] > 0
        else (fp.monthly_household_income if fp else 0.0)
    )
    seasonal_ag_income = fp.seasonal_agricultural_income if fp else 0.0
    household_exp = (
        monthly_budget["household_expenses"]
        if monthly_budget["household_expenses"] > 0
        else (fp.household_expenses if fp else 0.0)
    )
    farming_exp = fp.farming_expenses if fp else 0.0
    existing_loans_total = fp.existing_loans if fp else 0.0
    loans = db.query(models.LoanRecord).filter(models.LoanRecord.user_id == user.id).all()
    monthly_emi_sum = sum(l.estimated_emi for l in loans) + monthly_budget["loan_obligations"]
    if loans:
        existing_loans_total = max(existing_loans_total, sum(l.principal for l in loans))

    savings_goals = db.query(models.SavingsGoal).filter(models.SavingsGoal.user_id == user.id).all()
    goals_saved = sum(g.current_saved_amount for g in savings_goals)
    current_savings = max(fp.current_savings if fp else 0.0, goals_saved)
    emergency_amt = max(
        fp.emergency_fund_amount if fp else 0.0,
        sum(g.current_saved_amount for g in savings_goals if g.is_emergency_fund),
    )

    total_lessons = db.query(models.Lesson).filter(models.Lesson.is_remedial == False).count()  # noqa: E712
    completed_count = (
        db.query(models.CompletedLesson)
        .filter(models.CompletedLesson.user_id == user.id)
        .count()
    )
    quizzes = db.query(models.QuizAttempt).filter(models.QuizAttempt.user_id == user.id).all()
    avg_quiz = round(sum(q.score_percent for q in quizzes) / len(quizzes), 1) if quizzes else 0.0

    assessments = (
        db.query(models.AssessmentResult)
        .filter(models.AssessmentResult.user_id == user.id)
        .order_by(models.AssessmentResult.created_at.asc())
        .all()
    )
    awareness_score = assessments[-1].score_percent if assessments else (avg_quiz if quizzes else 45.0)

    health = calculate_financial_health_score(
        monthly_income=monthly_income,
        seasonal_ag_income=seasonal_ag_income,
        household_expenses=household_exp,
        farming_expenses=farming_exp,
        existing_loans_monthly=monthly_emi_sum,
        current_savings=current_savings,
        emergency_fund_amount=emergency_amt,
        awareness_score_percent=awareness_score,
        keeps_written_budget=len(incomes) + len(expenses) > 0,
    )

    reminders = (
        db.query(models.Reminder)
        .filter(models.Reminder.user_id == user.id, models.Reminder.is_completed == False)  # noqa: E712
        .order_by(models.Reminder.due_date.asc())
        .limit(4)
        .all()
    )

    tip = DAILY_TIPS[date.today().toordinal() % len(DAILY_TIPS)]
    total_overview_income = round(monthly_income + (seasonal_ag_income / 6.0), 2)
    total_overview_expenses = round(household_exp + (farming_exp / 6.0) + monthly_emi_sum, 2)

    return {
        "profile": _serialize_user(user),
        "financial_overview": {
            "household_income": total_overview_income,
            "total_expenses": total_overview_expenses,
            "available_balance": round(total_overview_income - total_overview_expenses, 2),
            "current_savings": round(current_savings, 2),
            "outstanding_loan_amount": round(existing_loans_total, 2),
            "emergency_fund_amount": round(emergency_amt, 2),
            "emergency_savings_status": (
                "Prepared" if emergency_amt >= max(5000.0, household_exp * 2) else ("Building" if emergency_amt > 0 else "Not started")
            ),
        },
        "health_score": health,
        "learning_progress": {
            "completed_lessons": completed_count,
            "total_lessons": total_lessons,
            "pending_lessons": max(0, total_lessons - completed_count),
            "average_quiz_score": avg_quiz,
            "quiz_attempts": len(quizzes),
            "initial_assessment_score": assessments[0].score_percent if assessments else None,
            "latest_assessment_score": assessments[-1].score_percent if assessments else None,
        },
        "daily_tip": tip,
        "notifications": [
            {
                "id": r.id,
                "title": r.title,
                "category": r.category,
                "due_date": r.due_date,
                "amount": r.amount,
            }
            for r in reminders
        ]
        + [
            {
                "id": "fraud-alert-static",
                "title": "Fraud Alert: Never share OTP or UPI PIN to receive PM-KISAN or crop payments.",
                "category": "fraud_alert",
                "due_date": date.today().isoformat(),
                "amount": 0,
            }
        ],
    }


@router.delete("")
def delete_profile_data(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    """Allow users to delete all saved household & personal financial data."""
    if user.is_demo:
        return {"deleted": False, "message": "Sample demonstration profile cannot be permanently deleted."}

    uid = user.id
    for model_cls in (
        models.IncomeRecord,
        models.ExpenseRecord,
        models.AgriculturalRecord,
        models.SavingsGoal,
        models.LoanRecord,
        models.CompletedLesson,
        models.AssessmentResult,
        models.QuizAttempt,
        models.SimulationAttempt,
        models.Reminder,
        models.FinancialHealthReport,
    ):
        db.query(model_cls).filter(model_cls.user_id == uid).delete()

    db.delete(user)
    db.commit()
    return {"deleted": True, "message": "All saved household profile and financial records have been deleted."}
