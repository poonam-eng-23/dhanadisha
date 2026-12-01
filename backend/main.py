import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Ensure backend directory is on sys.path when invoked from project root
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from database import Base, SessionLocal, engine
from routers import (
    assessments,
    assistant,
    budget,
    calendar_reminders,
    fraud,
    learning,
    loans,
    profiles,
    savings,
    schemes,
    simulations,
)
from services.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Automatically create SQLite tables and seed educational & demo data on startup."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="DHANADISHA API",
    description="Integrated, Personalised Financial Literacy and Household Financial Resilience Platform for Rural Communities",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in allowed_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profiles.router)
app.include_router(budget.router)
app.include_router(savings.router)
app.include_router(loans.router)
app.include_router(learning.router)
app.include_router(schemes.router)
app.include_router(simulations.router)
app.include_router(fraud.router)
app.include_router(assessments.router)
app.include_router(calendar_reminders.router)
app.include_router(assistant.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "DHANADISHA"}


# Serve built React frontend if available
FRONTEND_DIST = BACKEND_DIR.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
