from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AGRO-C Plant Disease Detection"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/agroc_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # AWS/S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "agroc-images"
    S3_ENDPOINT_URL: Optional[str] = None  # For MinIO
    
    # ML Service
    ML_SERVICE_URL: str = "http://localhost:8080"
    ML_MODEL_VERSION: str = "v1.0"
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_ENABLED: bool = True
    
    # Treatment Database
    TREATMENT_DB_URL: str = "postgresql://user:password@localhost/treatment_db"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Environment-specific overrides
if os.getenv("ENVIRONMENT") == "production":
    settings.DEBUG = False
    settings.ALLOWED_HOSTS = [
        "agroc.example.com",
        "api.agroc.example.com"
    ]
elif os.getenv("ENVIRONMENT") == "development":
    settings.DEBUG = True
    settings.ALLOWED_HOSTS = ["*"] 