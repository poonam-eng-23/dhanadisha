from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/calendar", tags=["Financial Calendar & Reminders"])


@router.get("")
def list_reminders(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    reminders = (
        db.query(models.Reminder)
        .filter(models.Reminder.user_id == user.id)
        .order_by(models.Reminder.due_date.asc())
        .all()
    )
    return {
        "reminders": [
            {
                "id": r.id,
                "title": r.title,
                "category": r.category,
                "due_date": r.due_date,
                "amount": r.amount,
                "is_completed": r.is_completed,
                "notes": r.notes,
            }
            for r in reminders
        ]
    }


@router.post("")
def create_reminder(
    payload: schemas.ReminderPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = models.Reminder(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "title": rec.title,
        "category": rec.category,
        "due_date": rec.due_date,
        "amount": rec.amount,
        "is_completed": rec.is_completed,
        "notes": rec.notes,
    }


@router.patch("/{reminder_id}/toggle")
def toggle_reminder(
    reminder_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.Reminder).filter(models.Reminder.id == reminder_id, models.Reminder.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    rec.is_completed = not rec.is_completed
    db.commit()
    return {"id": rec.id, "is_completed": rec.is_completed}


@router.delete("/{reminder_id}")
def delete_reminder(
    reminder_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.Reminder).filter(models.Reminder.id == reminder_id, models.Reminder.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}
