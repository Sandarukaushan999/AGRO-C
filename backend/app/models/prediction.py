from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Can be anonymous
    image_url = Column(String, nullable=False)  # S3 URL or local path
    image_filename = Column(String, nullable=False)
    
    # Input metadata
    crop_type = Column(String, nullable=True)  # tomato, strawberry, etc.
    plant_age = Column(String, nullable=True)  # seedling, mature, etc.
    location = Column(String, nullable=True)  # Optional geolocation
    
    # Model results
    model_version = Column(String, nullable=False)
    healthy_or_diseased = Column(JSON, nullable=False)  # {"label": "diseased", "confidence": 0.96}
    disease_predictions = Column(JSON, nullable=True)  # [{"name": "Early Blight", "confidence": 0.87}]
    treatment_recommendations = Column(JSON, nullable=True)  # [{"type": "chemical", "name": "...", ...}]
    explainability_url = Column(String, nullable=True)  # Grad-CAM heatmap URL
    
    # User feedback
    is_reviewed = Column(Boolean, default=False)
    user_feedback = Column(String, nullable=True)  # correct, incorrect, uncertain
    user_rating = Column(Integer, nullable=True)  # 1-5 rating
    feedback_notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="predictions")
    
    def __repr__(self):
        return f"<Prediction(id={self.id}, user_id={self.user_id}, crop_type='{self.crop_type}')>" 