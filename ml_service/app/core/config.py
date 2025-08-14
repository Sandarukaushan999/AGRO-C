from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AGRO-C ML Service"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    
    # Model
    MODEL_VERSION: str = "v1.0"
    MODEL_PATH: str = "models/disease_classifier.pth"
    MODEL_CONFIG_PATH: str = "models/config.json"
    
    # Image processing
    IMAGE_SIZE: int = 224
    MEAN: List[float] = [0.485, 0.456, 0.406]
    STD: List[float] = [0.229, 0.224, 0.225]
    
    # Prediction
    CONFIDENCE_THRESHOLD: float = 0.5
    TOP_K_PREDICTIONS: int = 3
    
    # Disease classes (for tomato)
    DISEASE_CLASSES = [
        "Healthy",
        "Early Blight",
        "Late Blight", 
        "Powdery Mildew",
        "Bacterial Spot",
        "Septoria Leaf Spot",
        "Spider Mites",
        "Target Spot",
        "Yellow Leaf Curl Virus",
        "Mosaic Virus"
    ]
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_ENABLED: bool = True
    
    # GPU settings
    USE_GPU: bool = True
    DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Import torch after settings to avoid circular import
import torch 