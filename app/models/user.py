import enum
from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, ForeignKey, Enum, Float, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserRole(str, enum.Enum):
    user = "user"
    trainer = "trainer"
    admin = "admin"


class Gender(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"
    prefer_not_to_say = "prefer_not_to_say"


class FitnessLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class Goal(str, enum.Enum):
    weight_loss = "weight_loss"
    muscle_gain = "muscle_gain"
    fat_loss = "fat_loss"
    strength_gain = "strength_gain"
    body_recomposition = "body_recomposition"
    general_fitness = "general_fitness"
    endurance = "endurance"


class ActivityLevel(str, enum.Enum):
    sedentary = "sedentary"
    light = "light"
    moderate = "moderate"
    active = "active"
    very_active = "very_active"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.user, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    profile: Mapped["Profile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)

    name: Mapped[str | None] = mapped_column(String(120))
    age: Mapped[int | None] = mapped_column(Integer)
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender))
    height_cm: Mapped[float | None] = mapped_column(Float)
    weight_kg: Mapped[float | None] = mapped_column(Float)
    fitness_level: Mapped[FitnessLevel | None] = mapped_column(Enum(FitnessLevel))
    training_experience_years: Mapped[float | None] = mapped_column(Float)
    goal: Mapped[Goal | None] = mapped_column(Enum(Goal))
    target_weight_kg: Mapped[float | None] = mapped_column(Float)
    preferred_workout_days: Mapped[int | None] = mapped_column(Integer)  # per week
    available_equipment: Mapped[str | None] = mapped_column(String(255))  # comma separated
    dietary_preference: Mapped[str | None] = mapped_column(String(120))
    activity_level: Mapped[ActivityLevel | None] = mapped_column(Enum(ActivityLevel))
    sleep_hours_avg: Mapped[float | None] = mapped_column(Float)
    injuries_limitations: Mapped[str | None] = mapped_column(Text)
    gym_membership: Mapped[str | None] = mapped_column(String(255))

    # Derived / cached metrics from onboarding, recalculated as data changes
    bmi: Mapped[float | None] = mapped_column(Float)
    bmr: Mapped[float | None] = mapped_column(Float)
    tdee: Mapped[float | None] = mapped_column(Float)
    calorie_target: Mapped[float | None] = mapped_column(Float)
    protein_target_g: Mapped[float | None] = mapped_column(Float)

    user: Mapped["User"] = relationship(back_populates="profile")
