import enum
from datetime import datetime

from sqlalchemy import Float, DateTime, ForeignKey, String, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class BodyMeasurement(Base):
    __tablename__ = "body_measurements"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    weight_kg: Mapped[float | None] = mapped_column(Float)
    body_fat_pct: Mapped[float | None] = mapped_column(Float)
    waist_cm: Mapped[float | None] = mapped_column(Float)
    chest_cm: Mapped[float | None] = mapped_column(Float)
    hips_cm: Mapped[float | None] = mapped_column(Float)
    neck_cm: Mapped[float | None] = mapped_column(Float)
    left_arm_cm: Mapped[float | None] = mapped_column(Float)
    right_arm_cm: Mapped[float | None] = mapped_column(Float)
    left_thigh_cm: Mapped[float | None] = mapped_column(Float)
    right_thigh_cm: Mapped[float | None] = mapped_column(Float)
    calf_cm: Mapped[float | None] = mapped_column(Float)


class PhotoCategory(str, enum.Enum):
    front = "front"
    back = "back"
    left_side = "left_side"
    right_side = "right_side"


class ProgressPhoto(Base):
    __tablename__ = "progress_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    category: Mapped[PhotoCategory] = mapped_column(Enum(PhotoCategory), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    taken_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
