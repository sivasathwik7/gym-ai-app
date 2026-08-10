from datetime import datetime
from pydantic import BaseModel
from app.models.workout import MuscleCategory, Difficulty, SetType, WorkoutStatus, PRCategory

class ExerciseOut(BaseModel):
    id: int
    name: str
    category: MuscleCategory
    secondary_muscles: str | None = None
    equipment: str | None = None
    difficulty: Difficulty
    instructions: str | None = None
    form_tips: str | None = None
    common_mistakes: str | None = None
    recommended_rep_range: str | None = None
    is_cardio: bool

    model_config = {"from_attributes": True}


class ExerciseCreate(BaseModel):
    name: str
    category: MuscleCategory
    secondary_muscles: str | None = None
    equipment: str | None = None
    difficulty: Difficulty = Difficulty.beginner
    instructions: str | None = None
    form_tips: str | None = None
    common_mistakes: str | None = None
    recommended_rep_range: str | None = None
    is_cardio: bool = False


class SetCreate(BaseModel):
    set_number: int = 1
    weight_kg: float | None = None
    reps: int | None = None
    rpe: float | None = None
    set_type: SetType = SetType.working_set
    rest_seconds: int | None = None
    distance_km: float | None = None
    duration_seconds: int | None = None
    is_completed: bool = True
    notes: str | None = None


class SetOut(SetCreate):
    id: int
    completed_at: datetime | None = None

    model_config = {"from_attributes": True}


class WorkoutExerciseCreate(BaseModel):
    exercise_id: int
    order_index: int = 0
    notes: str | None = None
    sets: list[SetCreate] = []


class WorkoutExerciseOut(BaseModel):
    id: int
    exercise: ExerciseOut
    order_index: int
    sets: list[SetOut] = []

    model_config = {"from_attributes": True}


class WorkoutCreate(BaseModel):
    name: str
    scheduled_date: datetime | None = None
    started_at: datetime | None = None
    notes: str | None = None
    exercises: list[WorkoutExerciseCreate] = []


class WorkoutOut(BaseModel):
    id: int
    name: str
    scheduled_date: datetime | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    status: WorkoutStatus
    notes: str | None = None
    exercises: list[WorkoutExerciseOut] = []

    model_config = {"from_attributes": True}


class PersonalRecordOut(BaseModel):
    id: int
    exercise: ExerciseOut
    category: PRCategory
    value: float
    previous_value: float | None = None
    achieved_at: datetime

    model_config = {"from_attributes": True}
