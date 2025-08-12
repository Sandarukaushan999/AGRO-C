from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class PredictionRequest(BaseModel):
    crop_type: Optional[str] = Field(None, description="Type of crop (e.g., tomato, strawberry)")
    plant_age: Optional[str] = Field(None, description="Plant growth stage (e.g., seedling, mature)")
    location: Optional[str] = Field(None, description="Optional location information")

class DiseasePrediction(BaseModel):
    name: str = Field(..., description="Disease name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    scientific_name: Optional[str] = Field(None, description="Scientific name of the disease")

class TreatmentRecommendation(BaseModel):
    type: str = Field(..., description="Treatment type: chemical, cultural, organic, biological")
    name: str = Field(..., description="Treatment name")
    active_ingredient: Optional[str] = Field(None, description="Active ingredient for chemical treatments")
    dosage: Optional[str] = Field(None, description="Recommended dosage")
    application: Optional[str] = Field(None, description="Application instructions")
    safety_warnings: Optional[str] = Field(None, description="Safety warnings")
    local_regulations: Optional[str] = Field(None, description="Local regulatory information")

class PredictionResponse(BaseModel):
    healthy_or_diseased: Dict[str, Any] = Field(..., description="Binary classification result")
    disease_predictions: Optional[List[DiseasePrediction]] = Field(None, description="Disease predictions if diseased")
    treatment_recommendations: Optional[List[TreatmentRecommendation]] = Field(None, description="Treatment recommendations")
    explainability_url: Optional[str] = Field(None, description="URL to Grad-CAM heatmap")
    model_version: str = Field(..., description="Model version used")
    timestamp: datetime = Field(..., description="Prediction timestamp")
    disclaimer: str = Field(
        default="Treatment recommendations are informational only. Always consult certified agronomists and follow local regulations before applying any chemicals.",
        description="Safety disclaimer"
    )

class PredictionHistory(BaseModel):
    id: int
    image_url: str
    crop_type: Optional[str]
    healthy_or_diseased: Dict[str, Any]
    disease_predictions: Optional[List[DiseasePrediction]]
    model_version: str
    created_at: datetime
    user_feedback: Optional[str] = None
    user_rating: Optional[int] = None

    class Config:
        from_attributes = True

class FeedbackRequest(BaseModel):
    prediction_id: int = Field(..., description="Prediction ID to provide feedback for")
    feedback: str = Field(..., description="Feedback type: correct, incorrect, uncertain")
    rating: Optional[int] = Field(None, ge=1, le=5, description="User rating 1-5")
    notes: Optional[str] = Field(None, description="Additional feedback notes")

class BatchPredictionRequest(BaseModel):
    image_urls: List[str] = Field(..., description="List of image URLs to process")
    crop_type: Optional[str] = Field(None, description="Type of crop")
    plant_age: Optional[str] = Field(None, description="Plant growth stage")

class BatchPredictionResponse(BaseModel):
    predictions: List[PredictionResponse]
    total_processed: int
    successful: int
    failed: int
    errors: List[str] = [] 