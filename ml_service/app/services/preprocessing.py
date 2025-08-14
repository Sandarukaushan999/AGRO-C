import torch
import torchvision.transforms as transforms
from PIL import Image
import numpy as np
import cv2
import logging
from typing import Union, Tuple

from app.core.config import settings

logger = logging.getLogger(__name__)

class ImagePreprocessor:
    def __init__(self):
        # Define transforms for model input
        self.transform = transforms.Compose([
            transforms.Resize((settings.IMAGE_SIZE, settings.IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=settings.MEAN,
                std=settings.STD
            )
        ])
        
        # Define transforms for visualization
        self.vis_transform = transforms.Compose([
            transforms.Resize((settings.IMAGE_SIZE, settings.IMAGE_SIZE)),
            transforms.ToTensor()
        ])
    
    def preprocess(self, image: Union[Image.Image, np.ndarray, str]) -> torch.Tensor:
        """
        Preprocess image for model inference
        
        Args:
            image: PIL Image, numpy array, or file path
            
        Returns:
            Preprocessed tensor ready for model input
        """
        try:
            # Convert to PIL Image if needed
            if isinstance(image, str):
                image = Image.open(image).convert('RGB')
            elif isinstance(image, np.ndarray):
                image = Image.fromarray(image).convert('RGB')
            elif not isinstance(image, Image.Image):
                raise ValueError("Image must be PIL Image, numpy array, or file path")
            
            # Apply transforms
            tensor = self.transform(image)
            
            return tensor
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            raise Exception(f"Image preprocessing failed: {str(e)}")
    
    def preprocess_for_visualization(self, image: Union[Image.Image, np.ndarray, str]) -> torch.Tensor:
        """
        Preprocess image for visualization (without normalization)
        """
        try:
            # Convert to PIL Image if needed
            if isinstance(image, str):
                image = Image.open(image).convert('RGB')
            elif isinstance(image, np.ndarray):
                image = Image.fromarray(image).convert('RGB')
            elif not isinstance(image, Image.Image):
                raise ValueError("Image must be PIL Image, numpy array, or file path")
            
            # Apply transforms without normalization
            tensor = self.vis_transform(image)
            
            return tensor
            
        except Exception as e:
            logger.error(f"Error preprocessing image for visualization: {str(e)}")
            raise Exception(f"Image preprocessing failed: {str(e)}")
    
    def denormalize(self, tensor: torch.Tensor) -> torch.Tensor:
        """
        Denormalize tensor back to [0, 1] range for visualization
        """
        mean = torch.tensor(settings.MEAN).view(3, 1, 1)
        std = torch.tensor(settings.STD).view(3, 1, 1)
        
        return tensor * std + mean
    
    def tensor_to_pil(self, tensor: torch.Tensor) -> Image.Image:
        """
        Convert tensor to PIL Image
        """
        # Denormalize if needed
        if tensor.min() < 0 or tensor.max() > 1:
            tensor = self.denormalize(tensor)
        
        # Clamp to [0, 1]
        tensor = torch.clamp(tensor, 0, 1)
        
        # Convert to PIL
        tensor = tensor.cpu()
        if tensor.dim() == 4:
            tensor = tensor.squeeze(0)
        
        return transforms.ToPILImage()(tensor)
    
    def resize_image(self, image: Image.Image, size: Tuple[int, int]) -> Image.Image:
        """
        Resize image while maintaining aspect ratio
        """
        # Calculate aspect ratio
        w, h = image.size
        target_w, target_h = size
        
        # Calculate new dimensions
        ratio = min(target_w / w, target_h / h)
        new_w = int(w * ratio)
        new_h = int(h * ratio)
        
        # Resize
        resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Create new image with padding
        new_image = Image.new('RGB', size, (0, 0, 0))
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2
        new_image.paste(resized, (paste_x, paste_y))
        
        return new_image
    
    def enhance_image(self, image: Image.Image) -> Image.Image:
        """
        Apply basic image enhancement
        """
        # Convert to numpy for OpenCV operations
        img_array = np.array(image)
        
        # Convert to LAB color space
        lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        
        # Convert back to RGB
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return Image.fromarray(enhanced)
    
    def validate_image(self, image: Union[Image.Image, np.ndarray, str]) -> bool:
        """
        Validate image format and quality
        """
        try:
            # Convert to PIL Image
            if isinstance(image, str):
                image = Image.open(image)
            elif isinstance(image, np.ndarray):
                image = Image.fromarray(image)
            
            # Check if image is valid
            image.verify()
            
            # Reopen for further checks
            if isinstance(image, str):
                image = Image.open(image)
            elif isinstance(image, np.ndarray):
                image = Image.fromarray(image)
            
            # Check dimensions
            w, h = image.size
            if w < 50 or h < 50:
                return False
            
            # Check if image is not completely black or white
            img_array = np.array(image)
            if img_array.std() < 10:
                return False
            
            return True
            
        except Exception:
            return False 