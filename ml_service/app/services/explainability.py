import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2
import logging
from typing import Dict, Any, Optional, Tuple

logger = logging.getLogger(__name__)

class GradCAMExplainer:
    def __init__(self, model):
        self.model = model
        self.gradients = None
        self.features = None
        
        # Register hooks
        self._register_hooks()
    
    def _register_hooks(self):
        """Register hooks to capture gradients and features"""
        def forward_hook(module, input, output):
            self.features = output
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0]
        
        # Register hooks on the last convolutional layer
        # For EfficientNet, this is typically the last layer before global pooling
        target_layer = self.model.backbone.features[-1]
        target_layer.register_forward_hook(forward_hook)
        target_layer.register_backward_hook(backward_hook)
    
    def generate_heatmap(self, image_tensor: torch.Tensor, prediction_result: Dict[str, Any]) -> Optional[Image.Image]:
        """
        Generate Grad-CAM heatmap for the prediction
        
        Args:
            image_tensor: Input image tensor
            prediction_result: Model prediction result
            
        Returns:
            PIL Image with heatmap overlay
        """
        try:
            # Get the predicted class
            diseases = prediction_result.get("diseases", [])
            if not diseases:
                return None
            
            # Use the highest confidence prediction
            target_class = diseases[0]["name"]
            class_idx = self.model.class_names.index(target_class)
            
            # Generate heatmap
            heatmap = self._compute_gradcam(image_tensor, class_idx)
            
            # Overlay heatmap on original image
            overlay_image = self._overlay_heatmap(image_tensor, heatmap, target_class)
            
            return overlay_image
            
        except Exception as e:
            logger.error(f"Error generating heatmap: {str(e)}")
            return None
    
    def _compute_gradcam(self, image_tensor: torch.Tensor, class_idx: int) -> np.ndarray:
        """Compute Grad-CAM for a specific class"""
        # Ensure image is on correct device
        device = next(self.model.parameters()).device
        image_tensor = image_tensor.to(device)
        
        # Add batch dimension if needed
        if image_tensor.dim() == 3:
            image_tensor = image_tensor.unsqueeze(0)
        
        # Forward pass
        self.model.zero_grad()
        output = self.model(image_tensor)
        
        # Backward pass for target class
        target = output[0, class_idx]
        target.backward()
        
        # Get gradients and features
        gradients = self.gradients.detach().cpu()
        features = self.features.detach().cpu()
        
        # Compute weights
        weights = torch.mean(gradients, dim=(2, 3))
        
        # Generate heatmap
        heatmap = torch.zeros(features.shape[2:])
        for i, w in enumerate(weights[0]):
            heatmap += w * features[0, i, :, :]
        
        # Apply ReLU
        heatmap = F.relu(heatmap)
        
        # Normalize
        heatmap = heatmap.numpy()
        heatmap = (heatmap - heatmap.min()) / (heatmap.max() - heatmap.min() + 1e-8)
        
        # Resize to original image size
        heatmap = cv2.resize(heatmap, (224, 224))
        
        return heatmap
    
    def _overlay_heatmap(self, image_tensor: torch.Tensor, heatmap: np.ndarray, class_name: str) -> Image.Image:
        """Overlay heatmap on original image"""
        # Convert tensor to PIL image
        from app.services.preprocessing import ImagePreprocessor
        preprocessor = ImagePreprocessor()
        
        # Denormalize image
        denormalized = preprocessor.denormalize(image_tensor)
        image_pil = preprocessor.tensor_to_pil(denormalized)
        
        # Convert heatmap to RGB
        heatmap_rgb = np.zeros((224, 224, 3))
        heatmap_rgb[:, :, 0] = heatmap * 255  # Red channel
        heatmap_rgb = heatmap_rgb.astype(np.uint8)
        
        # Create heatmap PIL image
        heatmap_pil = Image.fromarray(heatmap_rgb, mode='RGB')
        
        # Blend images
        overlay = Image.blend(image_pil, heatmap_pil, alpha=0.6)
        
        # Add text label
        draw = ImageDraw.Draw(overlay)
        
        # Try to use a default font, fallback to basic if not available
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Add text with background
        text = f"Class: {class_name}"
        bbox = draw.textbbox((10, 10), text, font=font)
        draw.rectangle(bbox, fill='black')
        draw.text((10, 10), text, fill='white', font=font)
        
        return overlay
    
    def generate_multiple_heatmaps(self, image_tensor: torch.Tensor, prediction_result: Dict[str, Any]) -> Dict[str, Image.Image]:
        """Generate heatmaps for multiple predicted classes"""
        heatmaps = {}
        
        diseases = prediction_result.get("diseases", [])
        for disease in diseases[:3]:  # Top 3 predictions
            class_name = disease["name"]
            class_idx = self.model.class_names.index(class_name)
            
            heatmap = self._compute_gradcam(image_tensor, class_idx)
            overlay = self._overlay_heatmap(image_tensor, heatmap, class_name)
            
            heatmaps[class_name] = overlay
        
        return heatmaps
    
    def generate_attention_map(self, image_tensor: torch.Tensor) -> np.ndarray:
        """Generate attention map using the last layer features"""
        try:
            # Forward pass
            with torch.no_grad():
                output = self.model(image_tensor)
            
            # Get features from the last layer
            features = self.features.detach().cpu()
            
            # Compute attention map
            attention_map = torch.mean(features, dim=1).squeeze()
            attention_map = F.relu(attention_map)
            
            # Normalize
            attention_map = attention_map.numpy()
            attention_map = (attention_map - attention_map.min()) / (attention_map.max() - attention_map.min() + 1e-8)
            
            # Resize
            attention_map = cv2.resize(attention_map, (224, 224))
            
            return attention_map
            
        except Exception as e:
            logger.error(f"Error generating attention map: {str(e)}")
            return None 