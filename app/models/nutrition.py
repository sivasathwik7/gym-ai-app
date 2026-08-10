import enum
from datetime import datetime

from sqlalchemy import String, Float, DateTime, ForeignKey, Enum, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MealType(str, enum.Enum):
    breakfast = "breakfast"
    lunch = "lunch"
    dinner = "dinner"
    snack = "snack"
    drink = "drink"


class Food(Base):
    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)

    # Macros per 100g / serving
    serving_size_g: Mapped[float] = mapped_column(Float, default=100.0)
    calories: Mapped[float] = mapped_column(Float, nullable=False)
    protein_g: Mapped[float] = mapped_column(Float, default=0)
    carbs_g: Mapped[float] = mapped_column(Float, default=0)
    fat_g: Mapped[float] = mapped_column(Float, default=0)
    fiber_g: Mapped[float] = mapped_column(Float, default=0)


class NutritionLog(Base):
    """One row = one food logged against a meal, on a given date."""

    __tablename__ = "nutrition_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.id"), nullable=False)
    meal_type: Mapped[MealType] = mapped_column(Enum(MealType), nullable=False)
    servings: Mapped[float] = mapped_column(Float, default=1.0)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    food: Mapped["Food"] = relationship()


class WaterLog(Base):
    __tablename__ = "water_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    amount_ml: Mapped[float] = mapped_column(Float, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class CardioType(str, enum.Enum):
    running = "running"
    walking = "walking"
    cycling = "cycling"
    swimming = "swimming"
    stair_climbing = "stair_climbing"
    treadmill = "treadmill"
    elliptical = "elliptical"
    other = "other"


class CardioLog(Base):
    __tablename__ = "cardio_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    activity_type: Mapped[CardioType] = mapped_column(Enum(CardioType), nullable=False)
    duration_min: Mapped[float] = mapped_column(Float, nullable=False)
    distance_km: Mapped[float | None] = mapped_column(Float)
    calories_burned: Mapped[float | None] = mapped_column(Float)
    avg_heart_rate: Mapped[int | None] = mapped_column(Integer)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class StepLog(Base):
    __tablename__ = "step_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    steps: Mapped[int] = mapped_column(Integer, nullable=False)
    logged_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class SleepLog(Base):
    __tablename__ = "sleep_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    duration_hours: Mapped[float] = mapped_column(Float, nullable=False)
    quality_rating: Mapped[int | None] = mapped_column(Integer)  # 1-5
    resting_heart_rate: Mapped[int | None] = mapped_column(Integer)
    recovery_rating: Mapped[int | None] = mapped_column(Integer)  # 1-5
    soreness_rating: Mapped[int | None] = mapped_column(Integer)  # 1-5
    logged_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
