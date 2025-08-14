from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging

from app.core.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    """
    return {
        "status": "healthy",
        "service": "AGRO-C API",
        "version": "1.0.0"
    }

@router.get("/detailed")
async def detailed_health_check(request: Request, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Detailed health check including database and services
    """
    health_status = {
        "status": "healthy",
        "service": "AGRO-C API",
        "version": "1.0.0",
        "components": {}
    }
    
    # Check database
    try:
        db.execute("SELECT 1")
        health_status["components"]["database"] = "healthy"
    except Exception as e:
        health_status["components"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Check ML service
    try:
        ml_service = request.app.state.ml_service
        ml_healthy = await ml_service.health_check()
        health_status["components"]["ml_service"] = "healthy" if ml_healthy else "unhealthy"
        if not ml_healthy:
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["components"]["ml_service"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Check storage service
    try:
        storage_service = request.app.state.storage_service
        storage_healthy = await storage_service.health_check()
        health_status["components"]["storage_service"] = "healthy" if storage_healthy else "unhealthy"
        if not storage_healthy:
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["components"]["storage_service"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    return health_status 