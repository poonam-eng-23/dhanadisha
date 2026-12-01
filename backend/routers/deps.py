from fastapi import Depends, Header, Query
from sqlalchemy.orm import Session

import models
from database import get_db


def get_or_create_user(
    x_client_token: str | None = Header(default=None),
    client_token: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> models.User:
    """Resolve user by client_token without requiring login or registration."""
    token = (x_client_token or client_token or "guest-default").strip()[:100]
    user = db.query(models.User).filter(models.User.client_token == token).first()
    if user:
        return user

    user = models.User(
        client_token=token,
        display_name="Guest Household",
        is_demo=False,
        onboarding_completed=False,
        learning_level="Beginner",
        learning_preference="Both",
    )
    db.add(user)
    db.flush()
    db.add(models.HouseholdProfile(user_id=user.id))
    db.add(models.LanguagePreference(user_id=user.id))
    db.add(models.FinancialProfile(user_id=user.id))
    db.commit()
    db.refresh(user)
    return user
