from fastapi import APIRouter
from typing import Dict, Any
import logging

from app.main import app

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/info")
async def get_model_info() -> Dict[str, Any]:
    """
    Get information about the current ML model
    """
    try:
        ml_service = app.state.ml_service
        model_info = await ml_service.get_model_info()
        return model_info
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        return {
            "version": "unknown",
            "status": "error",
            "error": str(e)
        }

@router.get("/version")
async def get_model_version() -> Dict[str, str]:
    """
    Get the current model version
    """
    try:
        ml_service = app.state.ml_service
        model_info = await ml_service.get_model_info()
        return {
            "version": model_info.get("version", "unknown"),
            "last_updated": model_info.get("last_updated", "unknown")
        }
    except Exception as e:
        logger.error(f"Error getting model version: {str(e)}")
        return {
            "version": "unknown",
            "last_updated": "unknown"
        } 