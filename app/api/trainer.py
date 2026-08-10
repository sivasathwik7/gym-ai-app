from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Profile
from app.api.auth import get_current_user
from app.services.trainer_ai import (
    build_daily_ai_summary,
    weekly_training_summary,
    overtraining_check,
    strength_trend,
    recovery_flags,
    weight_trend
)

router = APIRouter(prefix="/api/trainer", tags=["AI Trainer & Analytics"])

@router.get("/summary")
def get_daily_ai_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    return build_daily_ai_summary(db, current_user.id, profile)

@router.get("/weekly")
def get_weekly_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return weekly_training_summary(db, current_user.id)

@router.get("/overtraining")
def get_overtraining_check(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return overtraining_check(db, current_user.id)

@router.get("/recovery")
def get_recovery_flags(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return recovery_flags(db, current_user.id)

@router.get("/weight-trend")
def get_weight_trend(days: int = 30, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return weight_trend(db, current_user.id, days=days)

@router.get("/strength-trend/{exercise_id}")
def get_strength_trend(exercise_id: int, days: int = 42, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return strength_trend(db, current_user.id, exercise_id=exercise_id, days=days)
