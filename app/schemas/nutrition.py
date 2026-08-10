from datetime import datetime

from pydantic import BaseModel

from app.models.nutrition import MealType, CardioType


class BodyMeasurementCreate(BaseModel):
    recorded_at: datetime | None = None
    weight_kg: float | None = None
    body_fat_pct: float | None = None
    waist_cm: float | None = None
    chest_cm: float | None = None
    hips_cm: float | None = None
    neck_cm: float | None = None
    left_arm_cm: float | None = None
    right_arm_cm: float | None = None
    left_thigh_cm: float | None = None
    right_thigh_cm: float | None = None
    calf_cm: float | None = None


class BodyMeasurementOut(BodyMeasurementCreate):
    id: int
    recorded_at: datetime

    model_config = {"from_attributes": True}


class FoodCreate(BaseModel):
    name: str
    serving_size_g: float = 100.0
    calories: float
    protein_g: float = 0
    carbs_g: float = 0
    fat_g: float = 0
    fiber_g: float = 0


class FoodOut(FoodCreate):
    id: int

    model_config = {"from_attributes": True}


class NutritionLogCreate(BaseModel):
    food_id: int
    meal_type: MealType
    servings: float = 1.0
    logged_at: datetime | None = None


class NutritionLogOut(BaseModel):
    id: int
    food: FoodOut
    meal_type: MealType
    servings: float
    logged_at: datetime

    model_config = {"from_attributes": True}


class WaterLogCreate(BaseModel):
    amount_ml: float
    logged_at: datetime | None = None


class WaterLogOut(WaterLogCreate):
    id: int
    logged_at: datetime

    model_config = {"from_attributes": True}


class CardioLogCreate(BaseModel):
    activity_type: CardioType
    duration_min: float
    distance_km: float | None = None
    calories_burned: float | None = None
    avg_heart_rate: int | None = None
    logged_at: datetime | None = None


class CardioLogOut(CardioLogCreate):
    id: int
    logged_at: datetime

    model_config = {"from_attributes": True}


class StepLogCreate(BaseModel):
    steps: int
    logged_date: datetime | None = None


class StepLogOut(StepLogCreate):
    id: int
    logged_date: datetime

    model_config = {"from_attributes": True}


class SleepLogCreate(BaseModel):
    duration_hours: float
    quality_rating: int | None = None
    resting_heart_rate: int | None = None
    recovery_rating: int | None = None
    soreness_rating: int | None = None
    logged_date: datetime | None = None


class SleepLogOut(SleepLogCreate):
    id: int
    logged_date: datetime

    model_config = {"from_attributes": True}
