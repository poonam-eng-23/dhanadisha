from datetime import date
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


def _validate_non_negative(v: float) -> float:
    if v < 0:
        raise ValueError("Value cannot be negative.")
    return round(float(v), 2)


def _validate_iso_date(v: str) -> str:
    try:
        date.fromisoformat(v)
    except ValueError as exc:
        raise ValueError("Date must be in YYYY-MM-DD format.") from exc
    return v


class OnboardingPayload(BaseModel):
    client_token: str = Field(..., min_length=4, max_length=100)
    display_name: str = Field(default="Guest Farmer", min_length=1, max_length=120)
    language_code: str = Field(default="en", min_length=2, max_length=16)
    learning_preference: Literal["Text", "Audio", "Both"] = "Both"
    background: str = Field(default="Farmer", min_length=1, max_length=64)
    education_level: str = Field(default="Primary education", min_length=1, max_length=64)
    financial_awareness: str = Field(
        default="I am completely new to financial concepts.", min_length=1, max_length=128
    )
    # Optional household & financial info
    household_name: str = Field(default="My Household", max_length=120)
    state: str = Field(default="Karnataka", max_length=80)
    district: str = Field(default="", max_length=80)
    household_members: int = Field(default=4, ge=1, le=50)
    farming_category: str = Field(default="Small & Marginal Farmer", max_length=64)
    land_acres: float = Field(default=2.0, ge=0.0, le=10000.0)
    primary_crops: str = Field(default="Paddy, Ragi", max_length=200)
    monthly_household_income: float = Field(default=0.0, ge=0.0)
    seasonal_agricultural_income: float = Field(default=0.0, ge=0.0)
    farming_expenses: float = Field(default=0.0, ge=0.0)
    household_expenses: float = Field(default=0.0, ge=0.0)
    existing_loans: float = Field(default=0.0, ge=0.0)
    current_savings: float = Field(default=0.0, ge=0.0)
    emergency_savings_available: bool = False
    emergency_fund_amount: float = Field(default=0.0, ge=0.0)
    skipped_sensitive: bool = False


class ProfileUpdatePayload(BaseModel):
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    learning_preference: Optional[Literal["Text", "Audio", "Both"]] = None
    learning_level: Optional[Literal["Beginner", "Intermediate", "Advanced"]] = None
    background: Optional[str] = None
    education_level: Optional[str] = None
    financial_awareness: Optional[str] = None
    household_name: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    household_members: Optional[int] = Field(default=None, ge=1, le=50)
    farming_category: Optional[str] = None
    land_acres: Optional[float] = Field(default=None, ge=0.0)
    primary_crops: Optional[str] = None
    monthly_household_income: Optional[float] = Field(default=None, ge=0.0)
    seasonal_agricultural_income: Optional[float] = Field(default=None, ge=0.0)
    farming_expenses: Optional[float] = Field(default=None, ge=0.0)
    household_expenses: Optional[float] = Field(default=None, ge=0.0)
    existing_loans: Optional[float] = Field(default=None, ge=0.0)
    current_savings: Optional[float] = Field(default=None, ge=0.0)
    emergency_savings_available: Optional[bool] = None
    emergency_fund_amount: Optional[float] = Field(default=None, ge=0.0)


class LanguagePreferencePayload(BaseModel):
    language_code: Optional[str] = Field(default=None, min_length=2, max_length=16)
    text_size: Optional[Literal["small", "medium", "large"]] = None
    high_contrast: Optional[bool] = None
    explanation_mode: Optional[Literal["simple", "advanced"]] = None
    audio_enabled: Optional[bool] = None


class IncomeRecordPayload(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    income_group: Literal["agricultural", "non_agricultural"]
    category: str = Field(..., min_length=1, max_length=64)
    amount: float = Field(..., gt=0.0)
    budget_mode: Literal["monthly", "seasonal"] = "monthly"
    month_index: int = Field(default=1, ge=1, le=12)
    season_name: Optional[str] = Field(default="Kharif", max_length=32)
    notes: Optional[str] = ""


class ExpenseRecordPayload(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    expense_group: Literal["household", "agricultural", "loan"]
    category: str = Field(..., min_length=1, max_length=64)
    amount: float = Field(..., gt=0.0)
    budget_mode: Literal["monthly", "seasonal"] = "monthly"
    month_index: int = Field(default=1, ge=1, le=12)
    notes: Optional[str] = ""


class AgriculturalRecordPayload(BaseModel):
    season: Literal["Kharif", "Rabi", "Zaid"] = "Kharif"
    crop_name: str = Field(..., min_length=1, max_length=80)
    sowing_month: int = Field(..., ge=1, le=12)
    harvest_month: int = Field(..., ge=1, le=12)
    pre_harvest_cost: float = Field(..., ge=0.0)
    expected_harvest_income: float = Field(..., ge=0.0)
    waiting_months: int = Field(..., ge=1, le=12)
    notes: Optional[str] = ""


class SavingsGoalPayload(BaseModel):
    goal_name: str = Field(..., min_length=1, max_length=150)
    category: str = Field(default="General household savings", max_length=64)
    target_amount: float = Field(..., gt=0.0)
    current_saved_amount: float = Field(default=0.0, ge=0.0)
    target_date: str
    saving_frequency: Literal["weekly", "monthly"] = "monthly"
    is_emergency_fund: bool = False

    @field_validator("target_date")
    @classmethod
    def check_date(cls, v: str) -> str:
        return _validate_iso_date(v)


class SavingsDepositPayload(BaseModel):
    amount: float = Field(..., gt=0.0)
    note: Optional[str] = "Regular saving"


class LoanCalculatePayload(BaseModel):
    lender_label: str = Field(default="Loan Estimate", max_length=120)
    loan_type: str = Field(default="Crop Loan / KCC", max_length=64)
    principal: float = Field(..., gt=0.0, le=100000000.0)
    annual_interest_rate: float = Field(..., ge=0.0, le=100.0)
    tenure_months: int = Field(..., ge=1, le=360)
    processing_charges: float = Field(default=0.0, ge=0.0)
    repayment_frequency: Literal["monthly", "weekly", "quarterly", "seasonal"] = "monthly"
    save_record: bool = False


class LoanComparePayload(BaseModel):
    offers: List[LoanCalculatePayload] = Field(..., min_length=2, max_length=3)


class QuizSubmitPayload(BaseModel):
    answers: List[int] = Field(..., min_length=1)


class AssessmentSubmitPayload(BaseModel):
    assessment_type: Literal["initial", "final", "practice"] = "initial"
    answers: Dict[int, int]  # question_id -> selected_option_index


class SimulationRunPayload(BaseModel):
    scenario_key: Literal[
        "delayed_crop_income",
        "unexpected_medical_expense",
        "increased_farming_costs",
        "loan_repayment_difficulty",
        "seasonal_income_planning",
        "expenses_exceed_income",
    ]
    inputs: Dict[str, Any]


class FraudAnalyzePayload(BaseModel):
    message_text: str = Field(..., min_length=3, max_length=2000)
    language_code: str = Field(default="en", max_length=16)


class FraudQuizSubmitPayload(BaseModel):
    exercise_id: int
    selected_suspicious: bool


class ReminderPayload(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    category: Literal[
        "seasonal_income",
        "farming_expense",
        "loan_repayment",
        "savings_target",
        "learning",
        "fraud_alert",
    ]
    due_date: str
    amount: Optional[float] = Field(default=0.0, ge=0.0)
    notes: Optional[str] = ""

    @field_validator("due_date")
    @classmethod
    def check_date(cls, v: str) -> str:
        return _validate_iso_date(v)


class HealthCheckPayload(BaseModel):
    monthly_household_income: float = Field(..., ge=0.0)
    seasonal_agricultural_income: float = Field(..., ge=0.0)
    household_expenses: float = Field(..., ge=0.0)
    farming_expenses: float = Field(..., ge=0.0)
    existing_loans_monthly: float = Field(default=0.0, ge=0.0)
    existing_loans_total: float = Field(default=0.0, ge=0.0)
    current_savings: float = Field(..., ge=0.0)
    emergency_fund_amount: float = Field(..., ge=0.0)
    keeps_written_budget: bool = False
    knows_interest_rates: bool = False
    verified_digital_safety: bool = False


class VoiceSaathiPayload(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)
    language_code: str = Field(default="en", max_length=16)
    learning_level: str = Field(default="Beginner", max_length=32)
    explanation_mode: Literal["simple", "advanced"] = "simple"


class SchemeBridgePayload(BaseModel):
    state: str = Field(default="Karnataka", max_length=80)
    occupation: str = Field(default="Farmer", max_length=64)
    farming_category: str = Field(default="Small & Marginal Farmer", max_length=64)
    has_bank_account: bool = True
    owns_or_cultivates_land: bool = True
    annual_income_range: str = Field(default="Below ₹2,50,000", max_length=64)
