import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import calculate_budget_summary, calculate_seasonal_cashflow
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/budget", tags=["Smart Budget"])


@router.get("")
def get_budget_overview(
    budget_mode: str = Query(default="all", pattern="^(all|monthly|seasonal)$"),
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    incomes = db.query(models.IncomeRecord).filter(models.IncomeRecord.user_id == user.id).order_by(models.IncomeRecord.id.desc()).all()
    expenses = db.query(models.ExpenseRecord).filter(models.ExpenseRecord.user_id == user.id).order_by(models.ExpenseRecord.id.desc()).all()
    ag_records = db.query(models.AgriculturalRecord).filter(models.AgriculturalRecord.user_id == user.id).all()

    inc_dicts = [
        {
            "id": i.id,
            "title": i.title,
            "income_group": i.income_group,
            "category": i.category,
            "amount": i.amount,
            "budget_mode": i.budget_mode,
            "month_index": i.month_index,
            "season_name": i.season_name,
            "notes": i.notes,
        }
        for i in incomes
    ]
    exp_dicts = [
        {
            "id": e.id,
            "title": e.title,
            "expense_group": e.expense_group,
            "category": e.category,
            "amount": e.amount,
            "budget_mode": e.budget_mode,
            "month_index": e.month_index,
            "notes": e.notes,
        }
        for e in expenses
    ]
    ag_dicts = [
        {
            "id": a.id,
            "season": a.season,
            "crop_name": a.crop_name,
            "sowing_month": a.sowing_month,
            "harvest_month": a.harvest_month,
            "pre_harvest_cost": a.pre_harvest_cost,
            "expected_harvest_income": a.expected_harvest_income,
            "waiting_months": a.waiting_months,
            "notes": a.notes,
        }
        for a in ag_records
    ]

    summary = calculate_budget_summary(inc_dicts, exp_dicts, budget_mode=budget_mode)
    monthly_non_ag = sum(i["amount"] for i in inc_dicts if i["budget_mode"] == "monthly")
    monthly_home_exp = sum(e["amount"] for e in exp_dicts if e["budget_mode"] == "monthly")
    starting_cash = user.financial_profile.current_savings if user.financial_profile else 0.0

    seasonal_cashflow = calculate_seasonal_cashflow(
        ag_records=ag_dicts,
        monthly_non_ag_income=monthly_non_ag,
        monthly_household_expense=monthly_home_exp,
        starting_cash=starting_cash,
    )

    return {
        "summary": summary,
        "monthly_summary": calculate_budget_summary(inc_dicts, exp_dicts, "monthly"),
        "seasonal_summary": calculate_budget_summary(inc_dicts, exp_dicts, "seasonal"),
        "incomes": inc_dicts,
        "expenses": exp_dicts,
        "agricultural_records": ag_dicts,
        "seasonal_cashflow": seasonal_cashflow,
    }


@router.post("/incomes")
def create_income(
    payload: schemas.IncomeRecordPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = models.IncomeRecord(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, **payload.model_dump()}


@router.put("/incomes/{record_id}")
def update_income(
    record_id: int,
    payload: schemas.IncomeRecordPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.IncomeRecord).filter(models.IncomeRecord.id == record_id, models.IncomeRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Income record not found.")
    for k, v in payload.model_dump().items():
        setattr(rec, k, v)
    db.commit()
    return {"id": rec.id, **payload.model_dump()}


@router.delete("/incomes/{record_id}")
def delete_income(
    record_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.IncomeRecord).filter(models.IncomeRecord.id == record_id, models.IncomeRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Income record not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}


@router.post("/expenses")
def create_expense(
    payload: schemas.ExpenseRecordPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = models.ExpenseRecord(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, **payload.model_dump()}


@router.put("/expenses/{record_id}")
def update_expense(
    record_id: int,
    payload: schemas.ExpenseRecordPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.ExpenseRecord).filter(models.ExpenseRecord.id == record_id, models.ExpenseRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Expense record not found.")
    for k, v in payload.model_dump().items():
        setattr(rec, k, v)
    db.commit()
    return {"id": rec.id, **payload.model_dump()}


@router.delete("/expenses/{record_id}")
def delete_expense(
    record_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.ExpenseRecord).filter(models.ExpenseRecord.id == record_id, models.ExpenseRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Expense record not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}


@router.post("/agricultural")
def create_agricultural_cycle(
    payload: schemas.AgriculturalRecordPayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = models.AgriculturalRecord(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, **payload.model_dump()}


@router.delete("/agricultural/{record_id}")
def delete_agricultural_cycle(
    record_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.AgriculturalRecord).filter(models.AgriculturalRecord.id == record_id, models.AgriculturalRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Agricultural cycle not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}


@router.get("/report")
def download_budget_report(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    incomes = db.query(models.IncomeRecord).filter(models.IncomeRecord.user_id == user.id).all()
    expenses = db.query(models.ExpenseRecord).filter(models.ExpenseRecord.user_id == user.id).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["DHANADISHA Household Budget Report", f"Household: {user.display_name}"])
    writer.writerow([])
    writer.writerow(["Type", "Group", "Category", "Title", "Mode", "Amount (INR)"])
    for i in incomes:
        writer.writerow(["Income", i.income_group, i.category, i.title, i.budget_mode, i.amount])
    for e in expenses:
        writer.writerow(["Expense", e.expense_group, e.category, e.title, e.budget_mode, e.amount])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=dhanadisha_budget_report.csv"},
    )
