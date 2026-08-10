"""
Rule-based "AI Trainer" analytics engine.

Everything here reads real stored data and turns it into plain-language
observations — it never invents numbers. This keeps the feature honest and
fully offline. If an LLM API key is configured (see services/llm.py), the
facts produced here can be handed to a language model to phrase more
naturally; the underlying numbers always come from this module.
"""
from datetime import datetime, timedelta

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.workout import Workout, WorkoutExercise, WorkoutSet, Exercise, PersonalRecord, WorkoutStatus
from app.models.progress import BodyMeasurement
from app.models.nutrition import NutritionLog, SleepLog, CardioLog, StepLog
from app.models.user import Profile
from app.services.calculations import set_volume, epley_1rm


def _window(days: int) -> datetime:
    return datetime.utcnow() - timedelta(days=days)


def weekly_training_summary(db: Session, user_id: int) -> dict:
    since = _window(7)
    workouts = db.execute(
        select(Workout).where(
            Workout.user_id == user_id,
            Workout.status == WorkoutStatus.completed,
            Workout.finished_at >= since,
        )
    ).scalars().all()

    volume_by_muscle: dict[str, float] = {}
    total_volume = 0.0
    for w in workouts:
        for we in w.exercises:
            muscle = we.exercise.category.value
            for s in we.sets:
                vol = set_volume(s.weight_kg, s.reps)
                volume_by_muscle[muscle] = volume_by_muscle.get(muscle, 0) + vol
                total_volume += vol

    most_trained = max(volume_by_muscle, key=volume_by_muscle.get) if volume_by_muscle else None
    least_trained = min(volume_by_muscle, key=volume_by_muscle.get) if volume_by_muscle else None

    return {
        "workouts_completed": len(workouts),
        "total_volume_kg": round(total_volume, 1),
        "volume_by_muscle": {k: round(v, 1) for k, v in volume_by_muscle.items()},
        "most_trained_muscle": most_trained,
        "least_trained_muscle": least_trained,
    }


def weight_trend(db: Session, user_id: int, days: int = 30) -> dict:
    since = _window(days)
    rows = db.execute(
        select(BodyMeasurement)
        .where(BodyMeasurement.user_id == user_id, BodyMeasurement.recorded_at >= since,
               BodyMeasurement.weight_kg.is_not(None))
        .order_by(BodyMeasurement.recorded_at.asc())
    ).scalars().all()

    if len(rows) < 2:
        return {"data_points": len(rows), "change_kg": None, "direction": "insufficient_data"}

    change = round(rows[-1].weight_kg - rows[0].weight_kg, 1)
    direction = "up" if change > 0 else ("down" if change < 0 else "flat")
    return {"data_points": len(rows), "change_kg": change, "direction": direction,
            "start_kg": rows[0].weight_kg, "latest_kg": rows[-1].weight_kg}


def strength_trend(db: Session, user_id: int, exercise_id: int, days: int = 42) -> dict:
    since = _window(days)
    sets = db.execute(
        select(WorkoutSet)
        .join(WorkoutExercise, WorkoutSet.workout_exercise_id == WorkoutExercise.id)
        .join(Workout, WorkoutExercise.workout_id == Workout.id)
        .where(
            Workout.user_id == user_id,
            WorkoutExercise.exercise_id == exercise_id,
            WorkoutSet.completed_at >= since,
            WorkoutSet.weight_kg.is_not(None),
            WorkoutSet.reps.is_not(None),
        )
        .order_by(WorkoutSet.completed_at.asc())
    ).scalars().all()

    if not sets:
        return {"data_points": 0}

    est_1rms = [epley_1rm(s.weight_kg, s.reps) for s in sets]
    return {
        "data_points": len(sets),
        "first_est_1rm": est_1rms[0],
        "latest_est_1rm": est_1rms[-1],
        "pct_change": round(((est_1rms[-1] - est_1rms[0]) / est_1rms[0]) * 100, 1) if est_1rms[0] else None,
    }


def recovery_flags(db: Session, user_id: int, days: int = 7) -> dict:
    since = _window(days)
    sleep_rows = db.execute(
        select(SleepLog).where(SleepLog.user_id == user_id, SleepLog.logged_date >= since)
    ).scalars().all()

    flags = []
    avg_sleep = None
    if sleep_rows:
        avg_sleep = round(sum(r.duration_hours for r in sleep_rows) / len(sleep_rows), 1)
        if avg_sleep < 6.5:
            flags.append("low_average_sleep")
        soreness_vals = [r.soreness_rating for r in sleep_rows if r.soreness_rating is not None]
        if soreness_vals and (sum(soreness_vals) / len(soreness_vals)) >= 4:
            flags.append("high_soreness")
        recovery_vals = [r.recovery_rating for r in sleep_rows if r.recovery_rating is not None]
        if recovery_vals and (sum(recovery_vals) / len(recovery_vals)) <= 2:
            flags.append("low_recovery_rating")

    return {"avg_sleep_hours": avg_sleep, "flags": flags, "nights_logged": len(sleep_rows)}


def overtraining_check(db: Session, user_id: int, days: int = 7) -> dict:
    """Flags a naive overtraining signal: 6+ sessions/week with low logged recovery."""
    since = _window(days)
    session_count = db.scalar(
        select(func.count(Workout.id)).where(
            Workout.user_id == user_id, Workout.status == WorkoutStatus.completed, Workout.finished_at >= since
        )
    ) or 0
    recovery = recovery_flags(db, user_id, days)
    at_risk = session_count >= 6 and bool(recovery["flags"])
    return {"sessions_this_week": session_count, "recovery_flags": recovery["flags"], "overtraining_risk": at_risk}


def nutrition_consistency(db: Session, user_id: int, profile: Profile | None, days: int = 7) -> dict:
    since = _window(days)
    logs = db.execute(
        select(NutritionLog).where(NutritionLog.user_id == user_id, NutritionLog.logged_at >= since)
    ).scalars().all()

    by_day: dict[str, dict] = {}
    for log in logs:
        day = log.logged_at.date().isoformat()
        entry = by_day.setdefault(day, {"calories": 0.0, "protein": 0.0})
        scale = log.servings * (log.food.serving_size_g / log.food.serving_size_g)  # servings already scaled
        entry["calories"] += log.food.calories * log.servings
        entry["protein"] += log.food.protein_g * log.servings

    days_logged = len(by_day)
    avg_cal = round(sum(d["calories"] for d in by_day.values()) / days_logged, 0) if days_logged else None
    avg_protein = round(sum(d["protein"] for d in by_day.values()) / days_logged, 0) if days_logged else None

    protein_target = profile.protein_target_g if profile else None
    protein_hit_rate = None
    if days_logged and protein_target:
        hit_days = sum(1 for d in by_day.values() if d["protein"] >= protein_target * 0.9)
        protein_hit_rate = round(hit_days / days_logged * 100, 0)

    return {
        "days_logged": days_logged, "avg_calories": avg_cal, "avg_protein_g": avg_protein,
        "protein_target_g": protein_target, "protein_hit_rate_pct": protein_hit_rate,
    }


def build_daily_ai_summary(db: Session, user_id: int, profile: Profile | None) -> dict:
    """
    Aggregates the facts above into the structure the /ai/recommendations
    endpoint and the dashboard 'AI Coach' card consume. All fields are
    derived from real rows for this user; nothing is fabricated.
    """
    training = weekly_training_summary(db, user_id)
    weight = weight_trend(db, user_id)
    recovery = recovery_flags(db, user_id)
    overtraining = overtraining_check(db, user_id)
    nutrition = nutrition_consistency(db, user_id, profile)

    messages = []

    if training["workouts_completed"] == 0:
        messages.append("No completed workouts logged in the last 7 days — consider scheduling your next session.")
    else:
        messages.append(f"You completed {training['workouts_completed']} workout(s) this week "
                         f"with {training['total_volume_kg']} kg of total training volume.")
        if training["least_trained_muscle"]:
            messages.append(f"{training['least_trained_muscle'].title()} had the lowest training volume this week — "
                             "consider giving it more attention.")

    if weight["direction"] not in (None, "insufficient_data"):
        messages.append(f"Body weight has moved {weight['direction']} by {abs(weight['change_kg'])} kg "
                         "over the period tracked.")

    if overtraining["overtraining_risk"]:
        messages.append("High training frequency combined with low reported recovery — consider a lighter "
                         "week or an extra rest day.")

    if recovery["avg_sleep_hours"] is not None and recovery["avg_sleep_hours"] < 6.5:
        messages.append(f"Average sleep this week was {recovery['avg_sleep_hours']}h, below the "
                         "commonly recommended 7-9h range — this can affect recovery and performance.")

    if nutrition["days_logged"] == 0:
        messages.append("No nutrition logged this week — logging meals will let the coach track your intake.")
    elif nutrition["protein_hit_rate_pct"] is not None:
        messages.append(f"You hit your protein target on {nutrition['protein_hit_rate_pct']}% of logged days.")

    return {
        "training": training,
        "weight_trend": weight,
        "recovery": recovery,
        "overtraining": overtraining,
        "nutrition": nutrition,
        "coach_messages": messages,
        "disclaimer": "General fitness guidance based on your logged data — not medical advice.",
    }
