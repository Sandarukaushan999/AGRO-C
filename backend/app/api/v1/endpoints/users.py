from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active
    }

@router.get("/stats")
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user statistics
    """
    from app.models.prediction import Prediction
    
    # Count total predictions
    total_predictions = db.query(Prediction).filter(
        Prediction.user_id == current_user.id
    ).count()
    
    # Count predictions by status
    healthy_predictions = db.query(Prediction).filter(
        Prediction.user_id == current_user.id,
        Prediction.healthy_or_diseased.contains({"label": "healthy"})
    ).count()
    
    diseased_predictions = db.query(Prediction).filter(
        Prediction.user_id == current_user.id,
        Prediction.healthy_or_diseased.contains({"label": "diseased"})
    ).count()
    
    # Count feedback provided
    feedback_count = db.query(Prediction).filter(
        Prediction.user_id == current_user.id,
        Prediction.is_reviewed == True
    ).count()
    
    return {
        "total_predictions": total_predictions,
        "healthy_predictions": healthy_predictions,
        "diseased_predictions": diseased_predictions,
        "feedback_provided": feedback_count,
        "accuracy_rate": (healthy_predictions + diseased_predictions) / total_predictions if total_predictions > 0 else 0
    } 