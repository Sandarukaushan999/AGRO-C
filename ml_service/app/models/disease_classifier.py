import torch
import torch.nn as nn
import torchvision.models as models
import torch.nn.functional as F
import numpy as np
import json
import logging
from typing import Dict, List, Any, Optional
from PIL import Image
import os

from app.core.config import settings

logger = logging.getLogger(__name__)

class DiseaseClassifier(nn.Module):
    def __init__(self, num_classes: int = 10):
        super(DiseaseClassifier, self).__init__()
        
        # Use EfficientNet-B0 as backbone
        self.backbone = models.efficientnet_b0(pretrained=True)
        
        # Replace the classifier head
        num_features = self.backbone.classifier[1].in_features
        self.backbone.classifier = nn.Sequential(
            nn.Dropout(p=0.2),
            nn.Linear(num_features, 512),
            nn.ReLU(),
            nn.Dropout(p=0.2),
            nn.Linear(512, num_classes)
        )
        
        self.num_classes = num_classes
        self.class_names = settings.DISEASE_CLASSES
        
    def forward(self, x):
        return self.backbone(x)
    
    def predict_proba(self, x):
        """Get prediction probabilities"""
        with torch.no_grad():
            logits = self.forward(x)
            probs = F.softmax(logits, dim=1)
        return probs

class DiseaseClassifierService:
    def __init__(self):
        self.model = None
        self.device = torch.device(settings.DEVICE)
        self.class_names = settings.DISEASE_CLASSES
        
    async def load_model(self):
        """Load the trained model"""
        try:
            # Check if model file exists
            if not os.path.exists(settings.MODEL_PATH):
                logger.warning(f"Model file not found at {settings.MODEL_PATH}, using pretrained model")
                self.model = DiseaseClassifier(len(self.class_names))
                self.model.to(self.device)
                self.model.eval()
                return
            
            # Load model
            self.model = DiseaseClassifier(len(self.class_names))
            self.model.load_state_dict(torch.load(settings.MODEL_PATH, map_location=self.device))
            self.model.to(self.device)
            self.model.eval()
            
            logger.info(f"Model loaded successfully from {settings.MODEL_PATH}")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            # Fallback to pretrained model
            self.model = DiseaseClassifier(len(self.class_names))
            self.model.to(self.device)
            self.model.eval()
    
    async def predict(self, image_tensor: torch.Tensor) -> Dict[str, Any]:
        """Make prediction on image tensor"""
        if self.model is None:
            raise Exception("Model not loaded")
        
        try:
            # Ensure image is on correct device
            image_tensor = image_tensor.to(self.device)
            
            # Add batch dimension if needed
            if image_tensor.dim() == 3:
                image_tensor = image_tensor.unsqueeze(0)
            
            # Get predictions
            with torch.no_grad():
                logits = self.model(image_tensor)
                probabilities = F.softmax(logits, dim=1)
            
            # Get top predictions
            top_probs, top_indices = torch.topk(probabilities, settings.TOP_K_PREDICTIONS, dim=1)
            
            # Convert to lists
            top_probs = top_probs.cpu().numpy()[0]
            top_indices = top_indices.cpu().numpy()[0]
            
            # Get disease predictions
            disease_predictions = []
            for prob, idx in zip(top_probs, top_indices):
                disease_predictions.append({
                    "name": self.class_names[idx],
                    "confidence": float(prob)
                })
            
            # Determine if healthy or diseased
            healthy_idx = self.class_names.index("Healthy") if "Healthy" in self.class_names else 0
            healthy_prob = probabilities[0, healthy_idx].item()
            
            if healthy_prob > settings.CONFIDENCE_THRESHOLD:
                binary_result = {
                    "label": "healthy",
                    "confidence": healthy_prob
                }
            else:
                # Find highest non-healthy probability
                non_healthy_probs = []
                for i, class_name in enumerate(self.class_names):
                    if class_name != "Healthy":
                        non_healthy_probs.append((probabilities[0, i].item(), class_name))
                
                best_disease_prob, best_disease = max(non_healthy_probs)
                binary_result = {
                    "label": "diseased",
                    "confidence": best_disease_prob
                }
            
            return {
                "binary": binary_result,
                "diseases": disease_predictions,
                "all_probabilities": probabilities.cpu().numpy()[0].tolist()
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise Exception(f"Prediction failed: {str(e)}")
    
    def get_architecture_info(self) -> Dict[str, Any]:
        """Get model architecture information"""
        if self.model is None:
            return {"status": "not_loaded"}
        
        total_params = sum(p.numel() for p in self.model.parameters())
        trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        
        return {
            "backbone": "EfficientNet-B0",
            "total_parameters": total_params,
            "trainable_parameters": trainable_params,
            "num_classes": self.num_classes,
            "device": str(self.device)
        }
    
    def get_class_names(self) -> List[str]:
        """Get class names"""
        return self.class_names.copy()
    
    def get_model_summary(self) -> str:
        """Get model summary"""
        if self.model is None:
            return "Model not loaded"
        
        return str(self.model)

# Create global instance
classifier = DiseaseClassifierService() 