from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import calculate_savings_goal
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/savings", tags=["Savings Planner"])


def _serialize_goal(g: models.SavingsGoal) -> dict:
    calc = calculate_savings_goal(
        target_amount=g.target_amount,
        current_saved_amount=g.current_saved_amount,
        target_date_str=g.target_date,
        saving_frequency=g.saving_frequency,
    )
    return {
        "id": g.id,
        "goal_name": g.goal_name,
        "category": g.category,
        "target_amount": g.target_amount,
        "current_saved_amount": g.current_saved_amount,
        "target_date": g.target_date,
        "saving_frequency": g.saving_frequency,
        "is_emergency_fund": g.is_emergency_fund,
        "history": g.history or [],
        **calc,
    }


@router.get("")
def list_goals(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    goals = db.query(models.SavingsGoal).filter(models.SavingsGoal.user_id == user.id).order_by(models.SavingsGoal.id.desc()).all()
    serialized = [_serialize_goal(g) for g in goals]
    total_saved = sum(g["current_saved_amount"] for g in serialized)
    total_target = sum(g["target_amount"] for g in serialized)
    emergency_saved = sum(g["current_saved_amount"] for g in serialized if g["is_emergency_fund"])

    monthly_household_exp = user.financial_profile.household_expenses if user.financial_profile else 7500.0
    recommended_emergency = max(15000.0, round(monthly_household_exp * 3.0, 2))

    return {
        "goals": serialized,
        "total_saved": round(total_saved, 2),
        "total_target": round(total_target, 2),
        "emergency_planner": {
            "current_emergency_saved": round(emergency_saved, 2),
            "recommended_3_month_target": recommended_emergency,
            "coverage_percent": min(100.0, round((emergency_saved / recommended_emergency) * 100.0, 1)) if recommended_emergency > 0 else 0.0,
        },
        "habit_activities": [
            {"title": "Weekly Dairy / Market Change Box", "amount_tip": "₹100–₹250/week", "description": "Put aside small leftover market notes immediately into your savings jar or bank RD."},
            {"title": "Harvest Day 10% First Rule", "amount_tip": "10% of crop sale", "description": "Before buying optional items after harvest, transfer 10% straight to your emergency reserve."},
            {"title": "No-Leak Weekly Audit", "amount_tip": "Save ₹200/week", "description": "Skip 2 non-essential snack/impulse buys a week and deposit ₹200 into a goal."},
        ],
    }


@router.post("")
def create_goal(
    payload: schemas.SavingsGoalPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    history = []
    if payload.current_saved_amount > 0:
        history.append({"date": date.today().isoformat(), "amount": payload.current_saved_amount, "note": "Initial savings"})
    goal = models.SavingsGoal(user_id=user.id, history=history, **payload.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return _serialize_goal(goal)


@router.post("/{goal_id}/deposit")
def add_deposit(
    goal_id: int,
    payload: schemas.SavingsDepositPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    goal = db.query(models.SavingsGoal).filter(models.SavingsGoal.id == goal_id, models.SavingsGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found.")

    goal.current_saved_amount = round(goal.current_saved_amount + payload.amount, 2)
    hist = list(goal.history or [])
    hist.append({"date": date.today().isoformat(), "amount": payload.amount, "note": payload.note or "Deposit"})
    goal.history = hist
    db.commit()
    db.refresh(goal)
    return _serialize_goal(goal)


@router.delete("/{goal_id}")
def delete_goal(
    goal_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    goal = db.query(models.SavingsGoal).filter(models.SavingsGoal.id == goal_id, models.SavingsGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found.")
    db.delete(goal)
    db.commit()
    return {"deleted": True}
