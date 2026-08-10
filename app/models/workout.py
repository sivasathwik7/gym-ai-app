import enum
from datetime import datetime

from sqlalchemy import String, Float, Integer, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MuscleCategory(str, enum.Enum):
    chest = "chest"
    back = "back"
    shoulders = "shoulders"
    biceps = "biceps"
    triceps = "triceps"
    forearms = "forearms"
    legs = "legs"
    glutes = "glutes"
    calves = "calves"
    abs = "abs"
    cardio = "cardio"


class Difficulty(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class SetType(str, enum.Enum):
    warm_up = "warm_up"
    working_set = "working_set"
    drop_set = "drop_set"
    failure_set = "failure_set"
    superset = "superset"
    back_off_set = "back_off_set"


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    category: Mapped[MuscleCategory] = mapped_column(Enum(MuscleCategory), nullable=False)
    secondary_muscles: Mapped[str | None] = mapped_column(String(255))  # comma separated
    equipment: Mapped[str | None] = mapped_column(String(120))
    difficulty: Mapped[Difficulty] = mapped_column(Enum(Difficulty), default=Difficulty.beginner)
    instructions: Mapped[str | None] = mapped_column(Text)
    form_tips: Mapped[str | None] = mapped_column(Text)
    common_mistakes: Mapped[str | None] = mapped_column(Text)
    recommended_rep_range: Mapped[str | None] = mapped_column(String(30))  # e.g. "8-12"
    is_cardio: Mapped[bool] = mapped_column(Boolean, default=False)


class WorkoutStatus(str, enum.Enum):
    planned = "planned"
    in_progress = "in_progress"
    completed = "completed"
    skipped = "skipped"


class Workout(Base):
    __tablename__ = "workouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    scheduled_date: Mapped[datetime | None] = mapped_column(DateTime)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[WorkoutStatus] = mapped_column(Enum(WorkoutStatus), default=WorkoutStatus.planned)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    exercises: Mapped[list["WorkoutExercise"]] = relationship(
        back_populates="workout", cascade="all, delete-orphan", order_by="WorkoutExercise.order_index"
    )


class WorkoutExercise(Base):
    __tablename__ = "workout_exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    workout_id: Mapped[int] = mapped_column(ForeignKey("workouts.id"), nullable=False, index=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    workout: Mapped["Workout"] = relationship(back_populates="exercises")
    exercise: Mapped["Exercise"] = relationship()
    sets: Mapped[list["WorkoutSet"]] = relationship(back_populates="workout_exercise", cascade="all, delete-orphan")


class WorkoutSet(Base):
    __tablename__ = "workout_sets"

    id: Mapped[int] = mapped_column(primary_key=True)
    workout_exercise_id: Mapped[int] = mapped_column(ForeignKey("workout_exercises.id"), nullable=False, index=True)
    set_number: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_kg: Mapped[float | None] = mapped_column(Float)
    reps: Mapped[int | None] = mapped_column(Integer)
    rpe: Mapped[float | None] = mapped_column(Float)
    set_type: Mapped[SetType] = mapped_column(Enum(SetType), default=SetType.working_set)
    rest_seconds: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(String(255))
    completed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    workout_exercise: Mapped["WorkoutExercise"] = relationship(back_populates="sets")


class PRCategory(str, enum.Enum):
    heaviest_weight = "heaviest_weight"
    most_reps = "most_reps"
    highest_volume = "highest_volume"
    estimated_1rm = "estimated_1rm"
    longest_cardio_duration = "longest_cardio_duration"
    fastest_pace = "fastest_pace"
    longest_distance = "longest_distance"


class PersonalRecord(Base):
    __tablename__ = "personal_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"), nullable=False)
    category: Mapped[PRCategory] = mapped_column(Enum(PRCategory), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)  # kg, reps, kg (volume), kg (1RM), seconds, etc.
    previous_value: Mapped[float | None] = mapped_column(Float)
    achieved_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    exercise: Mapped["Exercise"] = relationship()
