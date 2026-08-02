"""
main.py — FastAPI application entry point.

Registers all routers, configures CORS, and initializes the database on startup.
This is the file that uvicorn runs.

Run with:
    cd backend
    uvicorn app.main:app --reload --port 8000
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import create_tables
from app.api import leads, qualification, chat, dashboard, followup, escalation

# ── Logging Setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


# ── Application Lifespan ───────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    logger.info("📦 Initializing database tables...")
    create_tables()
    logger.info("✅ Database ready")
    yield
    logger.info("👋 Shutting down application")


# ── FastAPI App ────────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## AI Lead Nurturing Agent API

A production-grade lead conversion workflow system for a Digital Marketing Institute.

### Workflow
1. **Leads** — Pre-seeded database of 20 institute leads
2. **Qualification** — MCQ form submission + rule-based scoring
3. **Classification** — Automatic HOT/WARM/COLD classification
4. **AI Counselor** — Gemini-powered conversational counseling
5. **Escalation** — AI intent-driven escalation to human counselors
6. **Follow-up** — Template-based follow-up generation

### AI Usage Policy
AI (Gemini) is used ONLY for counseling, intent detection, and course recommendation.
All other logic (scoring, classification, follow-up) is deterministic.
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ── CORS Middleware ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Register API Routers ───────────────────────────────────────────────────────
app.include_router(leads.router)
app.include_router(qualification.router)
app.include_router(chat.router)
app.include_router(dashboard.router)
app.include_router(followup.router)
app.include_router(escalation.router)


# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": settings.app_name}
