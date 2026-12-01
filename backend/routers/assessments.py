import csv
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import calculate_financial_health_score
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/assessments", tags=["My Progress & Health Check"])

CATEGORY_TO_LESSON_SLUG = {
    "Banking knowledge": "banking-savings-account",
    "Savings awareness": "savings-emergency-funds",
    "Budgeting": "household-budgeting",
    "Loan understanding": "loans-and-credit",
    "Digital payments": "digital-payments-upi",
    "Fraud awareness": "financial-fraud-awareness",
    "Government schemes": "schemes-kcc-pmkisan",
    "Financial planning": "agricultural-financial-planning",
}


@router.get("")
def get_assessment_overview(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    questions = db.query(models.AssessmentQuestion).all()
    results = (
        db.query(models.AssessmentResult)
        .filter(models.AssessmentResult.user_id == user.id)
        .order_by(models.AssessmentResult.created_at.asc())
        .all()
    )
    quiz_attempts = (
        db.query(models.QuizAttempt)
        .filter(models.QuizAttempt.user_id == user.id)
        .order_by(models.QuizAttempt.created_at.desc())
        .all()
    )
    completed_lessons = (
        db.query(models.CompletedLesson)
        .filter(models.CompletedLesson.user_id == user.id)
        .count()
    )

    initial = next((r for r in results if r.assessment_type == "initial"), None)
    final = next((r for r in reversed(results) if r.assessment_type == "final"), None)
    improvement_diff = (
        round(final.score_percent - initial.score_percent, 1)
        if initial and final
        else None
    )

    return {
        "questions": [
            {
                "id": q.id,
                "category": q.category,
                "difficulty": q.difficulty,
                "question_en": q.question_en,
                "question_kn": q.question_kn,
            }
            for q in questions
        ],
        "results_history": [
            {
                "id": r.id,
                "assessment_type": r.assessment_type,
                "score_percent": r.score_percent,
                "correct_answers": r.correct_answers,
                "total_questions": r.total_questions,
                "category_scores": r.category_scores,
                "strong_areas": r.strong_areas,
                "weak_areas": r.weak_areas,
                "recommended_lesson_slugs": r.recommended_lesson_slugs,
                "created_at": r.created_at.isoformat(),
            }
            for r in results
        ],
        "comparison": {
            "initial_score": initial.score_percent if initial else None,
            "final_score": final.score_percent if final else None,
            "improvement_difference": improvement_diff,
            "verified_improvement": improvement_diff is not None,
        },
        "quiz_attempts": [
            {
                "id": qa.id,
                "category": qa.category,
                "score_percent": qa.score_percent,
                "passed": qa.passed,
                "created_at": qa.created_at.isoformat(),
            }
            for qa in quiz_attempts[:12]
        ],
        "completed_lessons_count": completed_lessons,
        "streak_days": user.streak_days,
    }


@router.post("/submit")
def submit_assessment(
    payload: schemas.AssessmentSubmitPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    questions = db.query(models.AssessmentQuestion).all()
    q_map = {q.id: q for q in questions}
    if not payload.answers:
        raise HTTPException(status_code=400, detail="Please answer at least one question.")

    cat_totals = {}
    cat_correct = {}
    total_q = 0
    total_right = 0
    explanations = []

    for q_id, selected_idx in payload.answers.items():
        q = q_map.get(int(q_id))
        if not q:
            continue
        total_q += 1
        cat_totals[q.category] = cat_totals.get(q.category, 0) + 1
        is_right = int(selected_idx) == q.correct_index
        if is_right:
            total_right += 1
            cat_correct[q.category] = cat_correct.get(q.category, 0) + 1
        explanations.append(
            {
                "question_id": q.id,
                "category": q.category,
                "is_correct": is_right,
                "correct_index": q.correct_index,
                "explanation_en": q.question_en.get("explanation", ""),
                "explanation_kn": q.question_kn.get("explanation", ""),
            }
        )

    if total_q == 0:
        raise HTTPException(status_code=400, detail="No valid assessment questions matched.")

    category_scores = {}
    strong_areas = []
    weak_areas = []
    recommended_slugs = []

    for cat, cnt in cat_totals.items():
        pct = round((cat_correct.get(cat, 0) / cnt) * 100.0, 1)
        category_scores[cat] = pct
        if pct >= 75.0:
            strong_areas.append(cat)
        else:
            weak_areas.append(cat)
            slug = CATEGORY_TO_LESSON_SLUG.get(cat)
            if slug and slug not in recommended_slugs:
                recommended_slugs.append(slug)

    overall_pct = round((total_right / total_q) * 100.0, 1)

    res = models.AssessmentResult(
        user_id=user.id,
        assessment_type=payload.assessment_type,
        total_questions=total_q,
        correct_answers=total_right,
        score_percent=overall_pct,
        category_scores=category_scores,
        strong_areas=strong_areas,
        weak_areas=weak_areas,
        recommended_lesson_slugs=recommended_slugs,
    )
    db.add(res)
    db.commit()
    db.refresh(res)

    return {
        "id": res.id,
        "assessment_type": res.assessment_type,
        "score_percent": overall_pct,
        "correct_answers": total_right,
        "total_questions": total_q,
        "category_scores": category_scores,
        "strong_areas": strong_areas,
        "weak_areas": weak_areas,
        "recommended_lesson_slugs": recommended_slugs,
        "explanations": explanations,
    }


@router.get("/health-check")
def list_health_checks(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    reports = (
        db.query(models.FinancialHealthReport)
        .filter(models.FinancialHealthReport.user_id == user.id)
        .order_by(models.FinancialHealthReport.created_at.desc())
        .all()
    )
    return {
        "reports": [
            {
                "id": r.id,
                "overall_score": r.overall_score,
                "overall_status": r.overall_status,
                "inputs_snapshot": r.inputs_snapshot,
                "component_scores": r.component_scores,
                "report_sections": r.report_sections,
                "created_at": r.created_at.isoformat(),
            }
            for r in reports
        ]
    }


@router.post("/health-check")
def create_health_check(
    payload: schemas.HealthCheckPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    awareness_pts = 45.0
    if payload.knows_interest_rates:
        awareness_pts += 25.0
    if payload.verified_digital_safety:
        awareness_pts += 30.0

    health = calculate_financial_health_score(
        monthly_income=payload.monthly_household_income,
        seasonal_ag_income=payload.seasonal_agricultural_income,
        household_expenses=payload.household_expenses,
        farming_expenses=payload.farming_expenses,
        existing_loans_monthly=payload.existing_loans_monthly,
        current_savings=payload.current_savings,
        emergency_fund_amount=payload.emergency_fund_amount,
        awareness_score_percent=awareness_pts,
        keeps_written_budget=payload.keeps_written_budget,
    )

    sections = {
        "income_overview": f"Monthly household income ₹{payload.monthly_household_income:,.0f} plus seasonal farm income ₹{payload.seasonal_agricultural_income:,.0f}.",
        "expenditure_overview": f"Monthly household expenses ₹{payload.household_expenses:,.0f} and seasonal farming expenses ₹{payload.farming_expenses:,.0f}.",
        "savings_status": f"Total current savings ₹{payload.current_savings:,.0f}.",
        "loan_obligations": f"Monthly loan repayments ₹{payload.existing_loans_monthly:,.0f} (total loans ₹{payload.existing_loans_total:,.0f}).",
        "emergency_preparedness": f"Emergency reserve ₹{payload.emergency_fund_amount:,.0f} ({health['component_scores']['emergency_preparation']['score']}/20).",
        "financial_awareness": f"Awareness pillar score {health['component_scores']['financial_awareness']['score']}/15.",
        "areas_requiring_attention": health["attention_areas"],
        "practical_suggestions": health["suggestions"],
        "limitations": health["disclaimer"],
    }

    report = models.FinancialHealthReport(
        user_id=user.id,
        overall_score=health["overall_score"],
        overall_status=health["overall_status"],
        inputs_snapshot=payload.model_dump(),
        component_scores=health["component_scores"],
        report_sections=sections,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "id": report.id,
        "overall_score": report.overall_score,
        "overall_status": report.overall_status,
        "component_scores": report.component_scores,
        "report_sections": report.report_sections,
        "created_at": report.created_at.isoformat(),
    }


@router.get("/report")
def download_learning_report(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    results = db.query(models.AssessmentResult).filter(models.AssessmentResult.user_id == user.id).all()
    completed = db.query(models.CompletedLesson).filter(models.CompletedLesson.user_id == user.id).count()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["DHANADISHA Financial Learning Progress Report", f"Learner: {user.display_name}", f"Level: {user.learning_level}"])
    writer.writerow(["Completed Lessons", completed])
    writer.writerow([])
    writer.writerow(["Assessment Type", "Date", "Score %", "Correct", "Total", "Strong Areas", "Weak Areas"])
    for r in results:
        writer.writerow([
            r.assessment_type,
            r.created_at.date().isoformat(),
            r.score_percent,
            r.correct_answers,
            r.total_questions,
            "; ".join(r.strong_areas or []),
            "; ".join(r.weak_areas or []),
        ])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=dhanadisha_learning_report.csv"},
    )
