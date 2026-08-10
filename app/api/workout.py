from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.workout import Exercise, Workout, WorkoutExercise, WorkoutSet, PersonalRecord, WorkoutStatus, MuscleCategory
from app.schemas.workout import (
    ExerciseOut, ExerciseCreate, WorkoutCreate, WorkoutOut, PersonalRecordOut
)
from app.api.auth import get_current_user
from app.services.pr_tracker import check_and_record_prs

router = APIRouter(prefix="/api/workouts", tags=["Workouts"])

@router.get("/exercises", response_model=list[ExerciseOut])
def get_exercises(category: MuscleCategory | None = None, db: Session = Depends(get_db)):
    query = db.query(Exercise)
    if category:
        query = query.filter(Exercise.category == category)
    return query.all()

@router.post("/exercises", response_model=ExerciseOut)
def create_exercise(req: ExerciseCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    exercise = Exercise(
        name=req.name,
        category=req.category,
        difficulty=req.difficulty,
        instructions=req.instructions,
        form_tips=req.form_tips,
        common_mistakes=req.common_mistakes,
        recommended_rep_range=req.recommended_rep_range,
        is_cardio=req.is_cardio,
    )
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    return exercise

@router.get("", response_model=list[WorkoutOut])
def get_workouts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Workout).filter(Workout.user_id == current_user.id).order_by(Workout.started_at.desc()).all()

@router.post("", response_model=WorkoutOut)
def log_workout(req: WorkoutCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workout = Workout(
        user_id=current_user.id,
        name=req.name or f"Workout on {datetime.utcnow().strftime('%Y-%m-%d')}",
        notes=req.notes,
        status=WorkoutStatus.completed,
        started_at=req.started_at or datetime.utcnow(),
        finished_at=datetime.utcnow()
    )
    db.add(workout)
    db.commit()
    db.refresh(workout)

    total_prs_achieved = []

    for we_data in req.exercises:
        we = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=we_data.exercise_id,
            order_index=we_data.order_index,
        )
        db.add(we)
        db.commit()
        db.refresh(we)

        for s_data in we_data.sets:
            s = WorkoutSet(
                workout_exercise_id=we.id,
                set_number=s_data.set_number,
                set_type=s_data.set_type,
                weight_kg=s_data.weight_kg,
                reps=s_data.reps,
                rpe=s_data.rpe,
                rest_seconds=s_data.rest_seconds,
                notes=s_data.notes,
                completed_at=datetime.utcnow()
            )
            db.add(s)
            db.commit()
            db.refresh(s)

            if s_data.is_completed:
                # Trigger PR check
                prs = check_and_record_prs(db, current_user.id, we_data.exercise_id, s)
                total_prs_achieved.extend(prs)

    db.refresh(workout)
    return workout

@router.get("/prs", response_model=list[PersonalRecordOut])
def get_personal_records(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(PersonalRecord).filter(PersonalRecord.user_id == current_user.id).order_by(PersonalRecord.achieved_at.desc()).all()
