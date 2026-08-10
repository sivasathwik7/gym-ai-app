from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, Profile
from app.models.workout import Workout, PersonalRecord, WorkoutStatus
from app.models.nutrition import NutritionLog, SleepLog
from app.models.progress import BodyMeasurement
from app.api.auth import get_current_user
from app.services.trainer_ai import weekly_training_summary, nutrition_consistency, weight_trend, recovery_flags

router = APIRouter(prefix="/api/reports", tags=["Fitness Reports"])


@router.get("/weekly")
def get_weekly_fitness_report(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    training = weekly_training_summary(db, current_user.id)
    nutrition = nutrition_consistency(db, current_user.id, profile)
    recovery = recovery_flags(db, current_user.id)
    w_trend = weight_trend(db, current_user.id, days=7)
    
    since_7 = datetime.utcnow() - timedelta(days=7)
    prs_this_week = db.query(PersonalRecord).filter(
        PersonalRecord.user_id == current_user.id,
        PersonalRecord.achieved_at >= since_7
    ).all()
    
    return {
        "period": "Last 7 Days",
        "generated_at": datetime.utcnow().isoformat(),
        "training": {
            "workouts_completed": training.get("workouts_completed", 0),
            "total_volume_kg": training.get("total_volume_kg", 0),
            "most_trained_muscle": training.get("most_trained_muscle"),
            "least_trained_muscle": training.get("least_trained_muscle"),
            "prs_achieved_count": len(prs_this_week),
            "prs_list": [{"exercise": p.exercise.name if p.exercise else "Exercise", "value": p.value, "category": p.category} for p in prs_this_week]
        },
        "nutrition": {
            "days_logged": nutrition.get("days_logged", 0),
            "avg_calories": nutrition.get("avg_calories"),
            "avg_protein_g": nutrition.get("avg_protein_g"),
            "protein_hit_rate_pct": nutrition.get("protein_hit_rate_pct")
        },
        "recovery": {
            "avg_sleep_hours": recovery.get("avg_sleep_hours"),
        },
        "weight_change": {
            "direction": w_trend.get("direction"),
            "change_kg": w_trend.get("change_kg")
        },
        "ai_coach_verdict": f"You completed {training.get('workouts_completed', 0)} workouts this week with {training.get('total_volume_kg', 0)} kg volume and logged {len(prs_this_week)} PR(s). " +
                            (f"Protein hit rate was {nutrition.get('protein_hit_rate_pct')}%." if nutrition.get('protein_hit_rate_pct') else "Keep logging meals to track your nutrition consistency!")
    }


@router.get("/monthly")
def get_monthly_fitness_report(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    since_30 = datetime.utcnow() - timedelta(days=30)
    
    workouts_count = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.status == WorkoutStatus.completed,
        Workout.started_at >= since_30
    ).count()
    
    prs_count = db.query(PersonalRecord).filter(
        PersonalRecord.user_id == current_user.id,
        PersonalRecord.achieved_at >= since_30
    ).count()
    
    bms = db.query(BodyMeasurement).filter(
        BodyMeasurement.user_id == current_user.id,
        BodyMeasurement.recorded_at >= since_30
    ).order_by(BodyMeasurement.recorded_at.asc()).all()
    
    start_weight = bms[0].weight_kg if bms and bms[0].weight_kg else (profile.weight_kg if profile else None)
    end_weight = bms[-1].weight_kg if bms and bms[-1].weight_kg else (profile.weight_kg if profile else None)
    weight_delta = round(end_weight - start_weight, 1) if (start_weight and end_weight) else 0.0

    return {
        "period": "Last 30 Days",
        "generated_at": datetime.utcnow().isoformat(),
        "workouts_completed": workouts_count,
        "prs_achieved": prs_count,
        "starting_weight_kg": start_weight,
        "ending_weight_kg": end_weight,
        "weight_change_kg": weight_delta,
        "consistency_score": "High" if workouts_count >= 12 else ("Moderate" if workouts_count >= 6 else "Building Consistency"),
        "ai_coach_verdict": f"Monthly Report Summary: {workouts_count} workouts completed, {prs_count} PRs unlocked. Weight shifted by {weight_delta} kg over the 30-day tracking window."
    }
