from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.nutrition import Food, NutritionLog, WaterLog, CardioLog, StepLog, SleepLog
from app.schemas.nutrition import (
    FoodOut, FoodCreate, NutritionLogOut, NutritionLogCreate,
    WaterLogOut, WaterLogCreate, StepLogOut, StepLogCreate,
    SleepLogOut, SleepLogCreate, CardioLogOut, CardioLogCreate
)
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/nutrition", tags=["Nutrition & Lifestyle"])

@router.get("/foods", response_model=list[FoodOut])
def get_foods(query: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Food)
    if query:
        q = q.filter(Food.name.ilike(f"%{query}%"))
    return q.all()

@router.post("/foods", response_model=FoodOut)
def create_food(req: FoodCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    food = Food(
        name=req.name,
        created_by_user_id=current_user.id,
        is_public=False,
        serving_size_g=req.serving_size_g,
        calories=req.calories,
        protein_g=req.protein_g,
        carbs_g=req.carbs_g,
        fat_g=req.fat_g,
        fiber_g=req.fiber_g
    )
    db.add(food)
    db.commit()
    db.refresh(food)
    return food

@router.post("/logs", response_model=NutritionLogOut)
def log_food(req: NutritionLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = NutritionLog(
        user_id=current_user.id,
        food_id=req.food_id,
        meal_type=req.meal_type,
        servings=req.servings,
        logged_at=datetime.utcnow()
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.get("/logs", response_model=list[NutritionLogOut])
def get_today_nutrition(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    return db.query(NutritionLog).filter(
        NutritionLog.user_id == current_user.id,
        NutritionLog.logged_at >= today_start
    ).all()

@router.post("/water", response_model=WaterLogOut)
def log_water(req: WaterLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = WaterLog(
        user_id=current_user.id,
        amount_ml=req.amount_ml,
        logged_at=datetime.utcnow()
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.post("/steps", response_model=StepLogOut)
def log_steps(req: StepLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = StepLog(
        user_id=current_user.id,
        steps=req.steps,
        logged_date=datetime.utcnow()
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.post("/sleep", response_model=SleepLogOut)
def log_sleep(req: SleepLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = SleepLog(
        user_id=current_user.id,
        duration_hours=req.duration_hours,
        quality_rating=req.quality_rating,
        resting_heart_rate=req.resting_heart_rate,
        recovery_rating=req.recovery_rating,
        soreness_rating=req.soreness_rating,
        logged_date=datetime.utcnow()
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.post("/cardio", response_model=CardioLogOut)
def log_cardio(req: CardioLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = CardioLog(
        user_id=current_user.id,
        activity_type=req.activity_type,
        duration_min=req.duration_min,
        distance_km=req.distance_km,
        calories_burned=req.calories_burned,
        avg_heart_rate=req.avg_heart_rate,
        logged_at=datetime.utcnow()
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
