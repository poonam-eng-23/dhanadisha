from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from database import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    client_token = Column(String(100), unique=True, index=True, nullable=False)
    display_name = Column(String(120), nullable=False, default="Guest Farmer")
    is_demo = Column(Boolean, default=False, nullable=False)
    onboarding_completed = Column(Boolean, default=False, nullable=False)
    learning_level = Column(String(32), default="Beginner", nullable=False)  # Beginner, Intermediate, Advanced
    learning_preference = Column(String(32), default="Both", nullable=False)  # Text, Audio, Both
    background = Column(String(64), default="Farmer", nullable=False)
    education_level = Column(String(64), default="Primary education", nullable=False)
    financial_awareness = Column(String(128), default="I am completely new to financial concepts.", nullable=False)
    streak_days = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    household_profile = relationship("HouseholdProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    language_preference = relationship("LanguagePreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    financial_profile = relationship("FinancialProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")


class HouseholdProfile(Base):
    __tablename__ = "household_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    household_name = Column(String(120), nullable=False, default="My Household")
    state = Column(String(80), nullable=False, default="Karnataka")
    district = Column(String(80), nullable=True, default="")
    household_members = Column(Integer, default=4, nullable=False)
    farming_category = Column(String(64), default="Small & Marginal Farmer", nullable=False)
    land_acres = Column(Float, default=2.0, nullable=False)
    primary_crops = Column(String(200), default="Paddy, Ragi, Pulses", nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="household_profile")


class LanguagePreference(Base):
    __tablename__ = "language_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    language_code = Column(String(16), default="en", nullable=False)
    text_size = Column(String(16), default="medium", nullable=False)  # small, medium, large
    high_contrast = Column(Boolean, default=False, nullable=False)
    explanation_mode = Column(String(16), default="simple", nullable=False)  # simple, advanced
    audio_enabled = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="language_preference")


class FinancialProfile(Base):
    __tablename__ = "financial_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    monthly_household_income = Column(Float, default=0.0, nullable=False)
    seasonal_agricultural_income = Column(Float, default=0.0, nullable=False)
    farming_expenses = Column(Float, default=0.0, nullable=False)
    household_expenses = Column(Float, default=0.0, nullable=False)
    existing_loans = Column(Float, default=0.0, nullable=False)
    current_savings = Column(Float, default=0.0, nullable=False)
    emergency_savings_available = Column(Boolean, default=False, nullable=False)
    emergency_fund_amount = Column(Float, default=0.0, nullable=False)
    skipped_sensitive = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="financial_profile")


class IncomeRecord(Base):
    __tablename__ = "income_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(150), nullable=False)
    income_group = Column(String(32), nullable=False)  # agricultural, non_agricultural
    category = Column(String(64), nullable=False)  # Crop sales, Dairy income, Salary, etc.
    amount = Column(Float, nullable=False)
    budget_mode = Column(String(16), default="monthly", nullable=False)  # monthly, seasonal
    month_index = Column(Integer, default=1, nullable=False)  # 1..12
    season_name = Column(String(32), default="Kharif", nullable=True)
    notes = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class ExpenseRecord(Base):
    __tablename__ = "expense_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(150), nullable=False)
    expense_group = Column(String(32), nullable=False)  # household, agricultural, loan
    category = Column(String(64), nullable=False)  # Food, Seeds, Fertilisers, Existing loan repayments, etc.
    amount = Column(Float, nullable=False)
    budget_mode = Column(String(16), default="monthly", nullable=False)  # monthly, seasonal
    month_index = Column(Integer, default=1, nullable=False)
    notes = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class AgriculturalRecord(Base):
    __tablename__ = "agricultural_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    season = Column(String(32), nullable=False)  # Kharif, Rabi, Zaid
    crop_name = Column(String(80), nullable=False)
    sowing_month = Column(Integer, nullable=False)  # 1..12
    harvest_month = Column(Integer, nullable=False)  # 1..12
    pre_harvest_cost = Column(Float, default=0.0, nullable=False)
    expected_harvest_income = Column(Float, default=0.0, nullable=False)
    waiting_months = Column(Integer, default=4, nullable=False)
    notes = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class SavingsGoal(Base):
    __tablename__ = "savings_goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    goal_name = Column(String(150), nullable=False)
    category = Column(String(64), default="General household savings", nullable=False)
    target_amount = Column(Float, nullable=False)
    current_saved_amount = Column(Float, default=0.0, nullable=False)
    target_date = Column(String(32), nullable=False)  # YYYY-MM-DD
    saving_frequency = Column(String(16), default="monthly", nullable=False)  # weekly, monthly
    is_emergency_fund = Column(Boolean, default=False, nullable=False)
    history = Column(JSON, default=list, nullable=False)  # [{date, amount, note}]
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)


class LoanRecord(Base):
    __tablename__ = "loan_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lender_label = Column(String(120), default="Hypothetical Offer", nullable=False)
    loan_type = Column(String(64), default="Crop Loan / KCC", nullable=False)
    principal = Column(Float, nullable=False)
    annual_interest_rate = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)
    processing_charges = Column(Float, default=0.0, nullable=False)
    repayment_frequency = Column(String(16), default="monthly", nullable=False)
    estimated_emi = Column(Float, nullable=False)
    total_interest = Column(Float, nullable=False)
    total_repayment = Column(Float, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class LearningModule(Base):
    __tablename__ = "learning_modules"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(64), unique=True, index=True, nullable=False)
    order_index = Column(Integer, nullable=False)
    icon_name = Column(String(48), nullable=False)
    title_en = Column(String(150), nullable=False)
    title_kn = Column(String(150), nullable=False)
    description_en = Column(Text, nullable=False)
    description_kn = Column(Text, nullable=False)


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id", ondelete="CASCADE"), index=True, nullable=False)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    level = Column(String(32), default="Beginner", nullable=False)  # Beginner, Intermediate, Advanced
    is_remedial = Column(Boolean, default=False, nullable=False)
    content_en = Column(JSON, nullable=False)
    content_kn = Column(JSON, nullable=False)
    quiz_questions = Column(JSON, nullable=False)  # multilingual quiz array


class CompletedLesson(Base):
    __tablename__ = "completed_lessons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    score_percent = Column(Float, default=100.0, nullable=False)
    needs_review = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, default=utc_now, nullable=False)


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(64), index=True, nullable=False)
    difficulty = Column(String(32), default="Beginner", nullable=False)
    question_en = Column(JSON, nullable=False)  # {prompt, options, explanation}
    question_kn = Column(JSON, nullable=False)
    correct_index = Column(Integer, nullable=False)


class AssessmentResult(Base):
    __tablename__ = "assessment_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    assessment_type = Column(String(32), default="initial", nullable=False)  # initial, final, practice
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    score_percent = Column(Float, nullable=False)
    category_scores = Column(JSON, nullable=False)
    strong_areas = Column(JSON, nullable=False)
    weak_areas = Column(JSON, nullable=False)
    recommended_lesson_slugs = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    category = Column(String(64), nullable=False)
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    score_percent = Column(Float, nullable=False)
    passed = Column(Boolean, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class SimulationAttempt(Base):
    __tablename__ = "simulation_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    scenario_key = Column(String(64), nullable=False)
    scenario_title = Column(String(150), nullable=False)
    inputs = Column(JSON, nullable=False)
    outcome = Column(JSON, nullable=False)
    planning_score = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class FraudExercise(Base):
    __tablename__ = "fraud_exercises"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(64), nullable=False)
    message_en = Column(Text, nullable=False)
    message_kn = Column(Text, nullable=False)
    is_suspicious = Column(Boolean, nullable=False)
    red_flags_en = Column(JSON, nullable=False)
    red_flags_kn = Column(JSON, nullable=False)
    safe_action_en = Column(Text, nullable=False)
    safe_action_kn = Column(Text, nullable=False)
    explanation_en = Column(Text, nullable=False)
    explanation_kn = Column(Text, nullable=False)


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(150), nullable=False)
    category = Column(String(32), nullable=False)  # seasonal_income, farming_expense, loan_repayment, savings_target, learning, fraud_alert
    due_date = Column(String(32), nullable=False)  # YYYY-MM-DD
    amount = Column(Float, default=0.0, nullable=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class FinancialHealthReport(Base):
    __tablename__ = "financial_health_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    overall_score = Column(Integer, nullable=False)
    overall_status = Column(String(48), nullable=False)  # Good preparation, Needs attention, Requires improvement
    inputs_snapshot = Column(JSON, nullable=False)
    component_scores = Column(JSON, nullable=False)
    report_sections = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)
