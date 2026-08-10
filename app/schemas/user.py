from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.user import Gender, FitnessLevel, Goal, ActivityLevel


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class ForgotPassword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class ProfileOut(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: Gender | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    fitness_level: FitnessLevel | None = None
    training_experience_years: float | None = None
    goal: Goal | None = None
    target_weight_kg: float | None = None
    preferred_workout_days: int | None = None
    available_equipment: str | None = None
    dietary_preference: str | None = None
    activity_level: ActivityLevel | None = None
    sleep_hours_avg: float | None = None
    injuries_limitations: str | None = None
    gym_membership: str | None = None
    bmi: float | None = None
    bmr: float | None = None
    tdee: float | None = None
    calorie_target: float | None = None
    protein_target_g: float | None = None

    model_config = {"from_attributes": True}


class ProfileUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: Gender | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    fitness_level: FitnessLevel | None = None
    training_experience_years: float | None = None
    goal: Goal | None = None
    target_weight_kg: float | None = None
    preferred_workout_days: int | None = None
    available_equipment: str | None = None
    dietary_preference: str | None = None
    activity_level: ActivityLevel | None = None
    sleep_hours_avg: float | None = None
    injuries_limitations: str | None = None
    gym_membership: str | None = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
    onboarding_complete: bool
    created_at: datetime
    profile: ProfileOut | None = None

    model_config = {"from_attributes": True}


class OnboardingRequest(ProfileUpdate):
    """Same fields as profile update; onboarding just also flips the completion flag."""
    pass
