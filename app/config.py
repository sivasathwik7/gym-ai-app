import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "Gym & AI Trainer"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-gym-app-key-2026-hyper-secure")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    LLM_API_KEY: str | None = os.getenv("LLM_API_KEY", None)

settings = Settings()
