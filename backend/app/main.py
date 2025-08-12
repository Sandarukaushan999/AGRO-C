from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import logging
from contextlib import asynccontextmanager
from typing import Optional, List
import json
from datetime import datetime

from app.core.config import settings
from app.core.database import init_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.prediction import PredictionRequest, PredictionResponse, PredictionHistory
from app.services.ml_service import MLService
from app.services.storage_service import StorageService
from app.services.treatment_service import TreatmentService
from app.api.v1.api import api_router
from app.core.monitoring import setup_monitoring

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting AGRO-C Plant Disease Detection API...")
    await init_db()
    logger.info("Database initialized")
    
    # Initialize services
    app.state.ml_service = MLService()
    app.state.storage_service = StorageService()
    app.state.treatment_service = TreatmentService()
    logger.info("Services initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AGRO-C API...")

# Create FastAPI app
app = FastAPI(
    title="AGRO-C Plant Disease Detection API",
    description="AI-powered plant disease detection with treatment recommendations",
    version="1.0.0",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# Setup monitoring
setup_monitoring(app)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AGRO-C Plant Disease Detection API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    ) 