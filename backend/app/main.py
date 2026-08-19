"""
FastAPI application entrypoint.
Configures CORS, lifespan events, and includes routers.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.models import User, PredictionHistory  # noqa: F401 — ensure models are registered
from app.routers import auth, api
from app.services.storage_service import StorageService
from app.ml import classifier
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events.
    Runs startup tasks before yielding, and cleanup after.
    """
    # ── Startup ──────────────────────────────────────────
    logger.info("Starting Classipaws backend...")

    # 1. Create database tables if they don't exist
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ready.")

    # 2. Ensure the S3 bucket exists
    logger.info("Checking S3 bucket...")
    storage = StorageService()
    storage.ensure_bucket_exists()

    # 3. Load the ML model
    logger.info("Loading ML model...")
    classifier.load_model(settings.MODEL_PATH)
    logger.info("ML model loaded successfully.")

    logger.info("Classipaws backend is ready! 🐾")

    yield

    # ── Shutdown ─────────────────────────────────────────
    logger.info("Shutting down Classipaws backend...")


# ── Create the FastAPI app ───────────────────────────────
app = FastAPI(
    title="Classipaws API",
    description="Dog vs Cat AI Classifier — Backend API",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS — allow the Next.js frontend ────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # Next.js dev server
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Include routers ──────────────────────────────────────
app.include_router(auth.router)
app.include_router(api.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "classipaws-api"}
