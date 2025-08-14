from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any
import base64
import io
from PIL import Image
import numpy as np
import torch
import time

from app.core.config import settings
from app.models.disease_classifier import DiseaseClassifier
from app.services.preprocessing import ImagePreprocessor
from app.services.explainability import GradCAMExplainer
from app.core.monitoring import setup_monitoring

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global model instance
model = None
preprocessor = None
explainer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting AGRO-C ML Service...")
    
    global model, preprocessor, explainer
    
    # Initialize model
    model = DiseaseClassifier()
    await model.load_model()
    logger.info("Model loaded successfully")
    
    # Initialize preprocessor
    preprocessor = ImagePreprocessor()
    logger.info("Preprocessor initialized")
    
    # Initialize explainer
    explainer = GradCAMExplainer(model)
    logger.info("Explainer initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down ML Service...")

# Create FastAPI app
app = FastAPI(
    title="AGRO-C ML Service",
    description="Machine Learning service for plant disease detection",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup monitoring
setup_monitoring(app)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AGRO-C ML Service",
        "model_loaded": model is not None,
        "version": "1.0.0"
    }

@app.get("/model/info")
async def get_model_info():
    """Get model information"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "version": settings.MODEL_VERSION,
        "status": "loaded",
        "architecture": model.get_architecture_info(),
        "classes": model.get_class_names(),
        "last_updated": "2024-01-01T00:00:00Z"
    }

@app.post("/predict")
async def predict(request: Dict[str, Any]):
    """Predict disease from image"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        start_time = time.time()
        
        # Decode base64 image
        image_b64 = request.get("image")
        if not image_b64:
            raise HTTPException(status_code=400, detail="Image data required")
        
        image_data = base64.b64decode(image_b64)
        image = Image.open(io.BytesIO(image_data))
        
        # Preprocess image
        processed_image = preprocessor.preprocess(image)
        
        # Get prediction
        prediction_result = await model.predict(processed_image)
        
        # Generate explainability if requested
        explainability_url = None
        if request.get("generate_explainability", True):
            heatmap = explainer.generate_heatmap(processed_image, prediction_result)
            if heatmap is not None:
                # Convert heatmap to base64
                heatmap_buffer = io.BytesIO()
                heatmap.save(heatmap_buffer, format='PNG')
                heatmap_b64 = base64.b64encode(heatmap_buffer.getvalue()).decode('utf-8')
                explainability_url = f"data:image/png;base64,{heatmap_b64}"
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Prepare response
        response = {
            "healthy_or_diseased": prediction_result["binary"],
            "disease_predictions": prediction_result["diseases"],
            "explainability_url": explainability_url,
            "model_version": settings.MODEL_VERSION,
            "inference_time": duration,
            "confidence_threshold": settings.CONFIDENCE_THRESHOLD
        }
        
        logger.info(f"Prediction completed in {duration:.3f}s")
        return response
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict/file")
async def predict_file(file: UploadFile = File(...)):
    """Predict disease from uploaded file"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        start_time = time.time()
        
        # Read and validate image
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Preprocess image
        processed_image = preprocessor.preprocess(image)
        
        # Get prediction
        prediction_result = await model.predict(processed_image)
        
        # Generate explainability
        heatmap = explainer.generate_heatmap(processed_image, prediction_result)
        explainability_url = None
        if heatmap is not None:
            heatmap_buffer = io.BytesIO()
            heatmap.save(heatmap_buffer, format='PNG')
            heatmap_b64 = base64.b64encode(heatmap_buffer.getvalue()).decode('utf-8')
            explainability_url = f"data:image/png;base64,{heatmap_b64}"
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Prepare response
        response = {
            "healthy_or_diseased": prediction_result["binary"],
            "disease_predictions": prediction_result["diseases"],
            "explainability_url": explainability_url,
            "model_version": settings.MODEL_VERSION,
            "inference_time": duration,
            "confidence_threshold": settings.CONFIDENCE_THRESHOLD
        }
        
        logger.info(f"File prediction completed in {duration:.3f}s")
        return response
        
    except Exception as e:
        logger.error(f"File prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
        log_level="info"
    ) 