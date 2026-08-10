import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import engine, Base, SessionLocal
from app.core.seed import seed_database
from app.api.auth import router as auth_router
from app.api.workout import router as workout_router
from app.api.nutrition import router as nutrition_router
from app.api.progress import router as progress_router
from app.api.trainer import router as trainer_router
from app.api.ai_chat import router as ai_chat_router
from app.api.reports import router as reports_router

app = FastAPI(
    title="FitForge AI - AI Personal Trainer & Gym System",
    description="Next-Generation AI Gym, Nutrition, and Analytics OS",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router)
app.include_router(workout_router)
app.include_router(nutrition_router)
app.include_router(progress_router)
app.include_router(trainer_router)
app.include_router(ai_chat_router)
app.include_router(reports_router)

# Startup
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

# Mount Static Files
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def serve_index():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "FitForge AI API is running."}
