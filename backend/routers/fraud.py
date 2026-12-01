from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from ai.assistant import analyze_suspicious_message
from database import get_db

router = APIRouter(prefix="/api/fraud", tags=["FraudShield"])


@router.get("")
def get_fraud_center(db: Session = Depends(get_db)):
    exercises = db.query(models.FraudExercise).all()
    return {
        "safety_rules": [
            "Never share your OTP, UPI PIN, ATM PIN, CVV, or banking password with anyone.",
            "Remember: you NEVER enter a UPI PIN or scan a QR code to receive money.",
            "Always verify the receiver's name on screen before pressing Pay.",
            "Do not click shortened or unknown links in KYC, electricity, or prize SMS messages.",
            "Verify bank messages by visiting your branch or calling the official number printed on your passbook/debit card.",
        ],
        "reporting_guide": {
            "helpline": "1930",
            "portal": "https://cybercrime.gov.in",
            "instructions": (
                "If you suspect financial cyber fraud in India, call national helpline 1930 immediately or file a report at "
                "cybercrime.gov.in, and alert your bank branch to freeze compromised access. Always verify current helpline/portal details on official government websites."
            ),
        },
        "exercises": [
            {
                "id": e.id,
                "topic": e.topic,
                "message_en": e.message_en,
                "message_kn": e.message_kn,
            }
            for e in exercises
        ],
    }


@router.post("/analyze")
def analyze_message(payload: schemas.FraudAnalyzePayload):
    return analyze_suspicious_message(payload.message_text, payload.language_code)


@router.post("/quiz")
def check_fraud_exercise(payload: schemas.FraudQuizSubmitPayload, db: Session = Depends(get_db)):
    ex = db.query(models.FraudExercise).filter(models.FraudExercise.id == payload.exercise_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Fraud exercise not found.")
    is_correct = payload.selected_suspicious == ex.is_suspicious
    return {
        "exercise_id": ex.id,
        "is_correct": is_correct,
        "actual_is_suspicious": ex.is_suspicious,
        "red_flags_en": ex.red_flags_en,
        "red_flags_kn": ex.red_flags_kn,
        "safe_action_en": ex.safe_action_en,
        "safe_action_kn": ex.safe_action_kn,
        "explanation_en": ex.explanation_en,
        "explanation_kn": ex.explanation_kn,
    }
