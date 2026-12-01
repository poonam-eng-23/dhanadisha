from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/learning", tags=["Learn Finance"])


@router.get("")
def list_modules_and_progress(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    modules = db.query(models.LearningModule).order_by(models.LearningModule.order_index.asc()).all()
    lessons = db.query(models.Lesson).all()
    completed = db.query(models.CompletedLesson).filter(models.CompletedLesson.user_id == user.id).all()
    quiz_attempts = db.query(models.QuizAttempt).filter(models.QuizAttempt.user_id == user.id).order_by(models.QuizAttempt.created_at.desc()).all()

    completed_map = {c.lesson_id: c for c in completed}
    lessons_by_module = {}
    for l in lessons:
        lessons_by_module.setdefault(l.module_id, []).append(
            {
                "id": l.id,
                "slug": l.slug,
                "level": l.level,
                "is_remedial": l.is_remedial,
                "content_en": l.content_en,
                "content_kn": l.content_kn,
                "quiz_questions": l.quiz_questions,
                "completed": l.id in completed_map,
                "score_percent": completed_map[l.id].score_percent if l.id in completed_map else None,
                "needs_review": completed_map[l.id].needs_review if l.id in completed_map else False,
            }
        )

    completed_count = len([l for l in lessons if not l.is_remedial and l.id in completed_map])
    total_core = len([l for l in lessons if not l.is_remedial])

    badges = []
    if completed_count >= 1:
        badges.append({"id": "first_step", "title": "First Financial Step", "description": "Completed your first DHANADISHA lesson"})
    if completed_count >= 4:
        badges.append({"id": "steady_learner", "title": "Steady Rural Learner", "description": "Completed 4+ core financial lessons"})
    if completed_count >= total_core and total_core > 0:
        badges.append({"id": "finance_champion", "title": "Village Finance Champion", "description": "Completed all 12 learning categories"})
    if any(q.score_percent == 100 for q in quiz_attempts):
        badges.append({"id": "quiz_star", "title": "100% Quiz Star", "description": "Scored 100% on a lesson quiz"})

    weak_lessons = [c.lesson_id for c in completed if c.needs_review]

    return {
        "user_level": user.learning_level,
        "completed_count": completed_count,
        "total_core_lessons": total_core,
        "weak_lesson_ids": weak_lessons,
        "badges": badges,
        "modules": [
            {
                "id": m.id,
                "slug": m.slug,
                "order_index": m.order_index,
                "icon_name": m.icon_name,
                "title_en": m.title_en,
                "title_kn": m.title_kn,
                "description_en": m.description_en,
                "description_kn": m.description_kn,
                "lessons": lessons_by_module.get(m.id, []),
            }
            for m in modules
        ],
    }


@router.post("/lessons/{lesson_id}/quiz")
def submit_lesson_quiz(
    lesson_id: int,
    payload: schemas.QuizSubmitPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    module = db.query(models.LearningModule).filter(models.LearningModule.id == lesson.module_id).first()
    questions = lesson.quiz_questions or []
    if len(payload.answers) != len(questions):
        raise HTTPException(status_code=400, detail="Answer count must match quiz questions.")

    correct = 0
    feedback = []
    for idx, q in enumerate(questions):
        is_right = payload.answers[idx] == q["correct_index"]
        if is_right:
            correct += 1
        feedback.append(
            {
                "question_index": idx,
                "is_correct": is_right,
                "correct_index": q["correct_index"],
                "explanation_en": q.get("explanation_en", ""),
                "explanation_kn": q.get("explanation_kn", ""),
            }
        )

    score_pct = round((correct / len(questions)) * 100.0, 1) if questions else 100.0
    passed = score_pct >= 70.0

    attempt = models.QuizAttempt(
        user_id=user.id,
        lesson_id=lesson.id,
        category=module.title_en if module else "General",
        total_questions=len(questions),
        correct_answers=correct,
        score_percent=score_pct,
        passed=passed,
    )
    db.add(attempt)

    comp = (
        db.query(models.CompletedLesson)
        .filter(models.CompletedLesson.user_id == user.id, models.CompletedLesson.lesson_id == lesson.id)
        .first()
    )
    if not comp:
        comp = models.CompletedLesson(
            user_id=user.id,
            lesson_id=lesson.id,
            score_percent=score_pct,
            needs_review=not passed,
        )
        db.add(comp)
    else:
        comp.score_percent = max(comp.score_percent, score_pct)
        comp.needs_review = not passed

    # Adaptive remedial lookup if weak score
    remedial_lesson = None
    if not passed:
        remedial = (
            db.query(models.Lesson)
            .filter(models.Lesson.module_id == lesson.module_id, models.Lesson.is_remedial == True)  # noqa: E712
            .first()
        )
        if remedial:
            remedial_lesson = {
                "id": remedial.id,
                "slug": remedial.slug,
                "title_en": remedial.content_en.get("title"),
                "title_kn": remedial.content_kn.get("title"),
            }

    db.commit()
    return {
        "score_percent": score_pct,
        "correct_answers": correct,
        "total_questions": len(questions),
        "passed": passed,
        "needs_remedial": not passed,
        "remedial_lesson": remedial_lesson,
        "feedback": feedback,
    }


@router.post("/lessons/{lesson_id}/complete")
def mark_lesson_completed(
    lesson_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    comp = (
        db.query(models.CompletedLesson)
        .filter(models.CompletedLesson.user_id == user.id, models.CompletedLesson.lesson_id == lesson.id)
        .first()
    )
    if not comp:
        comp = models.CompletedLesson(
            user_id=user.id,
            lesson_id=lesson.id,
            score_percent=100.0,
            needs_review=False,
        )
        db.add(comp)
        db.commit()
    return {"lesson_id": lesson_id, "completed": True}
