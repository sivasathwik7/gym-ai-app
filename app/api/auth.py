from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Profile
from app.schemas.user import (
    UserRegister, UserLogin, TokenPair, ProfileOut, ProfileUpdate, OnboardingRequest, UserOut
)
from app.core.security import hash_password, verify_password, create_access_token, decode_token
from app.services.calculations import calculate_all_metrics

router = APIRouter(prefix="/api/auth", tags=["Auth"])

def get_current_user(authorization: str | None = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")
    token = authorization.split(" ")[1]
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.post("/register", response_model=TokenPair)
def register(req: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Initialize profile
    profile = Profile(user_id=user.id)
    db.add(profile)
    db.commit()

    access_token = create_access_token({"sub": str(user.id)})
    return TokenPair(access_token=access_token, refresh_token=access_token)

@router.post("/login", response_model=TokenPair)
def login(req: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token({"sub": str(user.id)})
    return TokenPair(access_token=access_token, refresh_token=access_token)

@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/profile", response_model=ProfileOut)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        profile = Profile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

@router.post("/onboarding", response_model=ProfileOut)
def onboarding(req: OnboardingRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        profile = Profile(user_id=current_user.id)
        db.add(profile)

    for field, value in req.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    
    current_user.onboarding_complete = True

    # Calculate metrics
    metrics = calculate_all_metrics(
        weight_kg=profile.weight_kg,
        height_cm=profile.height_cm,
        age=profile.age,
        gender=profile.gender,
        goal=profile.goal,
        activity_level=profile.activity_level
    )

    profile.bmi = metrics["bmi"]
    profile.bmr = metrics["bmr"]
    profile.tdee = metrics["tdee"]
    profile.calorie_target = metrics["calorie_target"]
    profile.protein_target_g = metrics["protein_target_g"]

    db.commit()
    db.refresh(profile)
    return profile
