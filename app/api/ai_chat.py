from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User, Profile
from app.models.workout import Workout, PersonalRecord, WorkoutStatus, Exercise
from app.models.nutrition import NutritionLog, SleepLog
from app.models.progress import BodyMeasurement
from app.api.auth import get_current_user
from app.services.trainer_ai import weekly_training_summary, nutrition_consistency, weight_trend

router = APIRouter(prefix="/api/ai", tags=["AI Chat & Generator"])


class ChatRequest(BaseModel):
    question: str


class WorkoutGeneratorRequest(BaseModel):
    goal: str = "muscle_gain"
    days_per_week: int = 4
    duration_min: int = 60
    equipment: str = "full_gym"
    experience: str = "intermediate"


@router.post("/chat")
def ai_chat_coach(req: ChatRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = req.question.strip().lower()
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    # Gather real user stats
    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.status == WorkoutStatus.completed
    ).order_by(Workout.started_at.desc()).all()
    
    prs = db.query(PersonalRecord).filter(PersonalRecord.user_id == current_user.id).all()
    bms = db.query(BodyMeasurement).filter(BodyMeasurement.user_id == current_user.id).order_by(BodyMeasurement.recorded_at.desc()).all()
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_logs = db.query(NutritionLog).filter(
        NutritionLog.user_id == current_user.id,
        NutritionLog.logged_at >= today_start
    ).all()
    
    today_cal = sum(l.servings * (l.food.calories or 0) * (l.food.serving_size_g / 100) for l in today_logs if l.food)
    today_prot = sum(l.servings * (l.food.protein_g or 0) * (l.food.serving_size_g / 100) for l in today_logs if l.food)
    
    weekly_sum = weekly_training_summary(db, current_user.id)
    w_trend = weight_trend(db, current_user.id)
    
    # Rules-based intelligent answer mapping grounded in actual data
    if any(k in q for k in ["weight", "scale", "fat", "decrease", "losing"]):
        current_w = bms[0].weight_kg if bms and bms[0].weight_kg else (profile.weight_kg if profile else None)
        target_w = profile.target_weight_kg if profile else None
        if not current_w:
            answer = "I don't have enough weight records logged yet. Log your body weight in the Body & Metrics tab so I can analyze your trend!"
        else:
            diff = f"{w_trend['change_kg']} kg" if w_trend.get('change_kg') else "stable"
            cal_t = Math_round(profile.calorie_target) if profile and profile.calorie_target else 2200
            answer = f"Your current recorded weight is {current_w} kg (target: {target_w or 'not set'} kg). Over recent entries, your weight trend is {diff}. To manage weight changes effectively, ensure your daily calorie intake stays near your calculated target of ~{cal_t} kcal/day with consistent tracking."

    elif any(k in q for k in ["chest", "bench", "press", "today"]):
        chest_prs = [p for p in prs if p.exercise and "bench" in p.exercise.name.lower()]
        best_bench = f"{chest_prs[0].value} kg" if chest_prs else "no PR recorded yet"
        answer = f"For a chest session today, focus on progressive overload! Your current Bench Press PR is {best_bench}. Recommended routine: 1) Barbell Bench Press (3-4 sets x 6-8 reps), 2) Incline Dumbbell Press (3 sets x 8-10 reps), 3) Cable/Dumbbell Chest Flyes (3 sets x 12-15 reps). Focus on full range of motion."

    elif any(k in q for k in ["eat", "dinner", "food", "meal", "recipe"]):
        needed_prot = max(0, (profile.protein_target_g or 160) - today_prot) if profile else 50
        answer = f"Today you've consumed {round(today_cal)} kcal and {round(today_prot, 1)}g protein. You have ~{round(needed_prot, 1)}g protein remaining for your target. Great dinner options: 1) 250g Grilled Chicken Breast with 150g Jasmine Rice & Broccoli (~450 kcal, 75g P), 2) 200g Baked Salmon with Sweet Potato (~480 kcal, 44g P)."

    elif any(k in q for k in ["improve", "bench", "pr", "record", "strength"]):
        if prs:
            top_prs = ", ".join([f"{p.exercise.name if p.exercise else 'Exercise'}: {p.value} {p.category.replace('_', ' ')}" for p in prs[:3]])
            answer = f"Yes! Here are your top logged Personal Records: {top_prs}. You completed {weekly_sum['workouts_completed']} workouts in the past 7 days with {weekly_sum['total_volume_kg']} kg total volume."
        else:
            answer = "You haven't logged any personal records yet! Complete working sets in the Workout Studio and PRs will auto-detect."

    elif any(k in q for k in ["calorie", "week", "consumed", "intake"]):
        n_summary = nutrition_consistency(db, current_user.id, profile)
        answer = f"In the past 7 days, you logged meals on {n_summary['days_logged']} days with an average daily calorie intake of {n_summary['avg_calories'] or 0} kcal and {n_summary['avg_protein_g'] or 0}g protein."

    elif any(k in q for k in ["neglect", "muscle", "imbalance", "volume"]):
        least = weekly_sum.get("least_trained_muscle")
        most = weekly_sum.get("most_trained_muscle")
        if least:
            answer = f"Based on your last 7 days of training, **{least.upper()}** has received the lowest volume ({weekly_sum['volume_by_muscle'].get(least, 0)} kg), while **{most.upper()}** received the highest. Consider giving {least} more focus in your next workout."
        else:
            answer = "Complete a few workout sessions this week so I can calculate your muscle volume distribution and check for imbalances!"

    elif any(k in q for k in ["create", "tomorrow", "plan", "routine", "workout"]):
        answer = f"Here is your customized session plan for tomorrow:\n• Exercise 1: Barbell Squats (4 sets x 6-8 reps)\n• Exercise 2: Romanian Deadlifts (3 sets x 8-10 reps)\n• Exercise 3: Leg Press (3 sets x 10-12 reps)\n• Exercise 4: Standing Calf Raises (4 sets x 15 reps)\nTake 90-120 seconds rest between working sets!"

    else:
        completed = len(workouts)
        name = profile.name if profile and profile.name else "Athlete"
        answer = f"Hello {name}! You have completed {completed} total workout sessions. Your daily target is {round(profile.calorie_target if profile and profile.calorie_target else 2500)} kcal and {round(profile.protein_target_g if profile and profile.protein_target_g else 175)}g protein. Ask me anything about your progress, nutrition, or workout plans!"

    return {
        "question": req.question,
        "answer": answer,
        "timestamp": datetime.utcnow().isoformat()
    }


def Math_round(val):
    return round(val) if val else 0


@router.post("/workout-generator")
def generate_ai_workout_plan(req: WorkoutGeneratorRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    days = max(1, min(6, req.days_per_week))
    goal = req.goal.replace("_", " ").title()

    splits = {
        1: [("Full Body Power", ["Barbell Squat", "Barbell Bench Press", "Lat Pulldown", "Overhead Press"])],
        2: [("Upper Body Focus", ["Barbell Bench Press", "Barbell Row", "Overhead Press", "Barbell Bicep Curl"]),
            ("Lower Body & Core", ["Barbell Squat", "Romanian Deadlift", "Leg Extensions", "Plank"])],
        3: [("Push (Chest/Shoulders/Triceps)", ["Barbell Bench Press", "Incline Dumbbell Press", "Overhead Press", "Tricep Rope Pushdown"]),
            ("Pull (Back/Biceps)", ["Conventional Deadlift", "Lat Pulldown", "Barbell Row", "Barbell Bicep Curl"]),
            ("Legs & Core", ["Barbell Squat", "Leg Press", "Lying Leg Curls", "Hanging Leg Raise"])],
        4: [("Upper Body Hypertrophy", ["Barbell Bench Press", "Barbell Row", "Incline Dumbbell Press", "Lat Pulldown"]),
            ("Lower Body Power", ["Barbell Squat", "Romanian Deadlift", "Leg Press", "Standing Calf Raises"]),
            ("Push & Core", ["Overhead Press", "Dumbbell Lateral Raise", "Chest Flyes (Cable/Dumbbell)", "Plank"]),
            ("Pull & Arms", ["Pull-ups", "Seated Cable Row", "Barbell Bicep Curl", "Skull Crushers (EZ-Bar)"])],
    }

    selected_split = splits.get(days, splits[4])
    
    plan_days = []
    for day_idx, (day_name, ex_names) in enumerate(selected_split, 1):
        day_exercises = []
        for ex_name in ex_names:
            ex_obj = db.query(Exercise).filter(Exercise.name.ilike(f"%{ex_name}%")).first()
            day_exercises.append({
                "exercise_name": ex_name,
                "category": ex_obj.category if ex_obj else "General",
                "sets": 4 if "Squat" in ex_name or "Bench" in ex_name or "Deadlift" in ex_name else 3,
                "reps": "6-8" if req.goal == "strength_gain" else "8-12",
                "rest_seconds": 120 if "Barbell" in ex_name else 90,
                "instructions": ex_obj.instructions if ex_obj else "Maintain controlled form through motion."
            })
        
        plan_days.append({
            "day": f"Day {day_idx}",
            "title": day_name,
            "exercises": day_exercises
        })

    return {
        "title": f"AI {days}-Day {goal} Plan",
        "goal": req.goal,
        "equipment": req.equipment,
        "experience": req.experience,
        "schedule": plan_days
    }
