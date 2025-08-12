import httpx
import logging
import asyncio
from typing import Dict, List, Optional, Any
from PIL import Image
import io
import base64
import json
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.base_url = settings.ML_SERVICE_URL
        self.model_version = settings.ML_MODEL_VERSION
        self.timeout = 30.0
        
    async def predict(self, image_data: bytes, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send image to ML service for prediction
        """
        try:
            # Encode image as base64
            image_b64 = base64.b64encode(image_data).decode('utf-8')
            
            # Prepare request payload
            payload = {
                "image": image_b64,
                "metadata": metadata,
                "model_version": self.model_version
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/predict",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"ML prediction successful: {result.get('healthy_or_diseased', {}).get('label', 'unknown')}")
                    return result
                else:
                    logger.error(f"ML service error: {response.status_code} - {response.text}")
                    raise Exception(f"ML service returned {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("ML service timeout")
            raise Exception("ML service timeout")
        except Exception as e:
            logger.error(f"Error calling ML service: {str(e)}")
            raise Exception(f"ML service error: {str(e)}")
    
    async def get_model_info(self) -> Dict[str, Any]:
        """
        Get model information and version
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/model/info")
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.warning(f"Could not get model info: {response.status_code}")
                    return {
                        "version": self.model_version,
                        "status": "unknown",
                        "last_updated": datetime.utcnow().isoformat()
                    }
                    
        except Exception as e:
            logger.warning(f"Error getting model info: {str(e)}")
            return {
                "version": self.model_version,
                "status": "unknown",
                "last_updated": datetime.utcnow().isoformat()
            }
    
    async def batch_predict(self, image_data_list: List[bytes], metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Process multiple images in batch
        """
        results = []
        
        # Process images concurrently
        tasks = []
        for image_data in image_data_list:
            task = self.predict(image_data, metadata)
            tasks.append(task)
        
        # Wait for all predictions to complete
        batch_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(batch_results):
            if isinstance(result, Exception):
                logger.error(f"Batch prediction failed for image {i}: {str(result)}")
                results.append({
                    "error": str(result),
                    "image_index": i
                })
            else:
                results.append(result)
        
        return results
    
    def validate_image(self, image_data: bytes) -> bool:
        """
        Validate image format and size
        """
        try:
            # Check file size
            if len(image_data) > settings.MAX_FILE_SIZE:
                return False
            
            # Validate image format
            image = Image.open(io.BytesIO(image_data))
            image.verify()
            
            # Check if format is supported
            image = Image.open(io.BytesIO(image_data))
            if image.format not in ['JPEG', 'PNG', 'WEBP']:
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"Image validation failed: {str(e)}")
            return False
    
    async def health_check(self) -> bool:
        """
        Check if ML service is healthy
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except Exception:
            return False 