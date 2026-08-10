from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import os
import uuid

from app.database import get_db
from app.models.user import User, Profile
from app.models.progress import BodyMeasurement, ProgressPhoto, PhotoCategory
from app.schemas.nutrition import BodyMeasurementOut, BodyMeasurementCreate
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/progress", tags=["Progress & Body Tracking"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/body", response_model=BodyMeasurementOut)
def log_body_measurement(req: BodyMeasurementCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bm = BodyMeasurement(
        user_id=current_user.id,
        weight_kg=req.weight_kg,
        body_fat_pct=req.body_fat_pct,
        waist_cm=req.waist_cm,
        chest_cm=req.chest_cm,
        hips_cm=req.hips_cm,
        neck_cm=req.neck_cm,
        left_arm_cm=req.left_arm_cm,
        right_arm_cm=req.right_arm_cm,
        left_thigh_cm=req.left_thigh_cm,
        right_thigh_cm=req.right_thigh_cm,
        calf_cm=req.calf_cm,
        recorded_at=datetime.utcnow()
    )
    db.add(bm)
    
    if req.weight_kg:
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        if profile:
            profile.weight_kg = req.weight_kg

    db.commit()
    db.refresh(bm)
    return bm


@router.get("/body", response_model=list[BodyMeasurementOut])
def get_body_measurements(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(BodyMeasurement).filter(
        BodyMeasurement.user_id == current_user.id
    ).order_by(BodyMeasurement.recorded_at.desc()).all()


@router.post("/photos")
async def upload_progress_photo(
    category: PhotoCategory = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ext = os.path.splitext(file.filename)[1] or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    contents = await file.read()
    with open(filepath, "wb") as f:
        f.write(contents)

    rel_url = f"/static/uploads/{filename}"
    photo = ProgressPhoto(
        user_id=current_user.id,
        category=category,
        file_path=rel_url,
        taken_at=datetime.utcnow()
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)

    return {
        "id": photo.id,
        "category": photo.category.value,
        "file_path": photo.file_path,
        "taken_at": photo.taken_at.isoformat()
    }


@router.get("/photos")
def get_progress_photos(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    photos = db.query(ProgressPhoto).filter(
        ProgressPhoto.user_id == current_user.id
    ).order_by(ProgressPhoto.taken_at.desc()).all()

    return [
        {
            "id": p.id,
            "category": p.category.value,
            "file_path": p.file_path,
            "taken_at": p.taken_at.isoformat()
        }
        for p in photos
    ]
