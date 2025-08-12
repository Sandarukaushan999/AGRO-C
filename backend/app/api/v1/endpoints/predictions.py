from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import logging
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user_optional
from app.models.user import User
from app.models.prediction import Prediction
from app.schemas.prediction import (
    PredictionRequest, PredictionResponse, PredictionHistory,
    FeedbackRequest, BatchPredictionRequest, BatchPredictionResponse
)
from app.services.ml_service import MLService
from app.services.storage_service import StorageService
from app.services.treatment_service import TreatmentService

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=PredictionResponse)
async def predict_disease(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    crop_type: Optional[str] = Form(None),
    plant_age: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Upload an image and get disease prediction with treatment recommendations
    """
    try:
        # Validate file
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image data
        image_data = await file.read()
        
        # Get services from app state (injected in main.py)
        from app.main import app
        ml_service = app.state.ml_service
        storage_service = app.state.storage_service
        treatment_service = app.state.treatment_service
        
        # Validate image
        if not ml_service.validate_image(image_data):
            raise HTTPException(status_code=400, detail="Invalid image format or size")
        
        # Upload image to storage
        storage_result = await storage_service.upload_image(
            image_data, file.filename, file.content_type
        )
        
        # Prepare metadata for ML service
        metadata = {
            "crop_type": crop_type or "tomato",
            "plant_age": plant_age,
            "location": location,
            "filename": file.filename,
            "file_size": len(image_data)
        }
        
        # Get prediction from ML service
        ml_result = await ml_service.predict(image_data, metadata)
        
        # Get treatment recommendations
        disease_predictions = ml_result.get("disease_predictions", [])
        treatments = treatment_service.get_treatments_for_predictions(
            disease_predictions, crop_type or "tomato"
        )
        
        # Add general treatments if no specific treatments found
        if not treatments:
            treatments = treatment_service.get_general_treatments(crop_type or "tomato")
        
        # Create prediction record in database
        prediction_record = Prediction(
            user_id=current_user.id if current_user else None,
            image_url=storage_result["url"],
            image_filename=storage_result["filename"],
            crop_type=crop_type,
            plant_age=plant_age,
            location=location,
            model_version=ml_result.get("model_version", "v1.0"),
            healthy_or_diseased=ml_result.get("healthy_or_diseased", {}),
            disease_predictions=disease_predictions,
            treatment_recommendations=treatments,
            explainability_url=ml_result.get("explainability_url")
        )
        
        db.add(prediction_record)
        db.commit()
        db.refresh(prediction_record)
        
        # Prepare response
        response = PredictionResponse(
            healthy_or_diseased=ml_result.get("healthy_or_diseased", {}),
            disease_predictions=disease_predictions,
            treatment_recommendations=treatments,
            explainability_url=ml_result.get("explainability_url"),
            model_version=ml_result.get("model_version", "v1.0"),
            timestamp=datetime.utcnow(),
            disclaimer=treatment_service.get_safety_disclaimer()
        )
        
        logger.info(f"Prediction completed for user {current_user.id if current_user else 'anonymous'}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in prediction endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/history", response_model=List[PredictionHistory])
async def get_prediction_history(
    skip: int = 0,
    limit: int = 20,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get prediction history for the current user
    """
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    predictions = db.query(Prediction).filter(
        Prediction.user_id == current_user.id
    ).order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
    
    return predictions

@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Submit feedback for a prediction
    """
    # Find the prediction
    prediction = db.query(Prediction).filter(Prediction.id == feedback.prediction_id).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    # Update prediction with feedback
    prediction.is_reviewed = True
    prediction.user_feedback = feedback.feedback
    prediction.user_rating = feedback.rating
    prediction.feedback_notes = feedback.notes
    
    db.commit()
    
    logger.info(f"Feedback submitted for prediction {feedback.prediction_id}")
    
    return {"message": "Feedback submitted successfully"}

@router.post("/batch", response_model=BatchPredictionResponse)
async def batch_predict(
    request: BatchPredictionRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Process multiple images in batch
    """
    # This is a simplified implementation
    # In production, you'd want to use Celery for background processing
    
    from app.main import app
    ml_service = app.state.ml_service
    storage_service = app.state.storage_service
    treatment_service = app.state.treatment_service
    
    results = []
    successful = 0
    failed = 0
    errors = []
    
    # Process each image URL
    for i, image_url in enumerate(request.image_urls):
        try:
            # Download image from URL (simplified)
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(image_url)
                if response.status_code != 200:
                    raise Exception(f"Failed to download image: {response.status_code}")
                
                image_data = response.content
            
            # Validate image
            if not ml_service.validate_image(image_data):
                raise Exception("Invalid image format or size")
            
            # Prepare metadata
            metadata = {
                "crop_type": request.crop_type or "tomato",
                "plant_age": request.plant_age,
                "source_url": image_url
            }
            
            # Get prediction
            ml_result = await ml_service.predict(image_data, metadata)
            
            # Get treatments
            disease_predictions = ml_result.get("disease_predictions", [])
            treatments = treatment_service.get_treatments_for_predictions(
                disease_predictions, request.crop_type or "tomato"
            )
            
            # Create response
            prediction_response = PredictionResponse(
                healthy_or_diseased=ml_result.get("healthy_or_diseased", {}),
                disease_predictions=disease_predictions,
                treatment_recommendations=treatments,
                explainability_url=ml_result.get("explainability_url"),
                model_version=ml_result.get("model_version", "v1.0"),
                timestamp=datetime.utcnow(),
                disclaimer=treatment_service.get_safety_disclaimer()
            )
            
            results.append(prediction_response)
            successful += 1
            
        except Exception as e:
            error_msg = f"Image {i+1}: {str(e)}"
            errors.append(error_msg)
            failed += 1
            logger.error(error_msg)
    
    return BatchPredictionResponse(
        predictions=results,
        total_processed=len(request.image_urls),
        successful=successful,
        failed=failed,
        errors=errors
    )

@router.get("/{prediction_id}", response_model=PredictionHistory)
async def get_prediction(
    prediction_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get a specific prediction by ID
    """
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    # Check if user has access to this prediction
    if current_user and prediction.user_id and prediction.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return prediction 