import boto3
import logging
import uuid
from typing import Optional, Dict, Any
from datetime import datetime
import os
from botocore.exceptions import ClientError, NoCredentialsError

from app.core.config import settings

logger = logging.getLogger(__name__)

class StorageService:
    def __init__(self):
        self.bucket_name = settings.S3_BUCKET_NAME
        self.region = settings.AWS_REGION
        
        # Initialize S3 client
        if settings.S3_ENDPOINT_URL:
            # For MinIO or other S3-compatible storage
            self.s3_client = boto3.client(
                's3',
                endpoint_url=settings.S3_ENDPOINT_URL,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
        else:
            # For AWS S3
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
    
    async def upload_image(self, image_data: bytes, filename: str, content_type: str) -> Dict[str, Any]:
        """
        Upload image to S3/MinIO storage
        """
        try:
            # Generate unique filename
            file_extension = os.path.splitext(filename)[1]
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # Create folder structure: year/month/day/filename
            today = datetime.utcnow()
            folder_path = f"images/{today.year}/{today.month:02d}/{today.day:02d}"
            s3_key = f"{folder_path}/{unique_filename}"
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=image_data,
                ContentType=content_type,
                Metadata={
                    'original_filename': filename,
                    'uploaded_at': today.isoformat(),
                    'file_size': str(len(image_data))
                }
            )
            
            # Generate URL
            if settings.S3_ENDPOINT_URL:
                # For MinIO
                url = f"{settings.S3_ENDPOINT_URL}/{self.bucket_name}/{s3_key}"
            else:
                # For AWS S3
                url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
            
            logger.info(f"Image uploaded successfully: {s3_key}")
            
            return {
                "url": url,
                "filename": unique_filename,
                "s3_key": s3_key,
                "size": len(image_data),
                "content_type": content_type
            }
            
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            raise Exception("Storage service not configured")
        except ClientError as e:
            logger.error(f"S3 upload error: {str(e)}")
            raise Exception(f"Upload failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected upload error: {str(e)}")
            raise Exception(f"Upload failed: {str(e)}")
    
    async def delete_image(self, s3_key: str) -> bool:
        """
        Delete image from S3/MinIO storage
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            logger.info(f"Image deleted successfully: {s3_key}")
            return True
            
        except ClientError as e:
            logger.error(f"S3 delete error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected delete error: {str(e)}")
            return False
    
    async def get_image_url(self, s3_key: str, expires_in: int = 3600) -> str:
        """
        Generate presigned URL for image access
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expires_in
            )
            return url
            
        except Exception as e:
            logger.error(f"Error generating presigned URL: {str(e)}")
            # Fallback to direct URL
            if settings.S3_ENDPOINT_URL:
                return f"{settings.S3_ENDPOINT_URL}/{self.bucket_name}/{s3_key}"
            else:
                return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
    
    async def upload_explainability_image(self, image_data: bytes, prediction_id: int) -> str:
        """
        Upload Grad-CAM heatmap image
        """
        try:
            filename = f"heatmap_{prediction_id}_{uuid.uuid4()}.png"
            result = await self.upload_image(image_data, filename, "image/png")
            return result["url"]
            
        except Exception as e:
            logger.error(f"Error uploading explainability image: {str(e)}")
            raise Exception(f"Failed to upload explainability image: {str(e)}")
    
    async def health_check(self) -> bool:
        """
        Check if storage service is healthy
        """
        try:
            # Try to list objects in bucket
            self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                MaxKeys=1
            )
            return True
            
        except Exception as e:
            logger.error(f"Storage health check failed: {str(e)}")
            return False 