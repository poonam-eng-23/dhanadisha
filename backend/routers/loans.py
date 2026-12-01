from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from calculations.engine import calculate_loan_emi, compare_loans
from database import get_db
from routers.deps import get_or_create_user

router = APIRouter(prefix="/api/loans", tags=["LoanLens"])


@router.get("")
def list_loans(
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    loans = db.query(models.LoanRecord).filter(models.LoanRecord.user_id == user.id).order_by(models.LoanRecord.id.desc()).all()
    return {
        "loans": [
            {
                "id": l.id,
                "lender_label": l.lender_label,
                "loan_type": l.loan_type,
                "principal": l.principal,
                "annual_interest_rate": l.annual_interest_rate,
                "tenure_months": l.tenure_months,
                "processing_charges": l.processing_charges,
                "repayment_frequency": l.repayment_frequency,
                "estimated_emi": l.estimated_emi,
                "total_interest": l.total_interest,
                "total_repayment": l.total_repayment,
            }
            for l in loans
        ]
    }


@router.post("/calculate")
def calculate_and_optionally_save_loan(
    payload: schemas.LoanCalculatePayload,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    calc = calculate_loan_emi(
        principal=payload.principal,
        annual_interest_rate=payload.annual_interest_rate,
        tenure_months=payload.tenure_months,
        processing_charges=payload.processing_charges,
        repayment_frequency=payload.repayment_frequency,
    )
    saved_id = None
    if payload.save_record:
        rec = models.LoanRecord(
            user_id=user.id,
            lender_label=payload.lender_label,
            loan_type=payload.loan_type,
            principal=payload.principal,
            annual_interest_rate=payload.annual_interest_rate,
            tenure_months=payload.tenure_months,
            processing_charges=payload.processing_charges,
            repayment_frequency=payload.repayment_frequency,
            estimated_emi=calc["estimated_emi"],
            total_interest=calc["total_interest"],
            total_repayment=calc["total_repayment"],
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        saved_id = rec.id
    return {**calc, "saved_id": saved_id}


@router.post("/compare")
def compare_loan_offers(payload: schemas.LoanComparePayload):
    offers = [o.model_dump() for o in payload.offers]
    return compare_loans(offers)


@router.delete("/{loan_id}")
def delete_loan(
    loan_id: int,
    user: models.User = Depends(get_or_create_user),
    db: Session = Depends(get_db),
):
    rec = db.query(models.LoanRecord).filter(models.LoanRecord.id == loan_id, models.LoanRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Loan record not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}
