from fastapi import FastAPI, Request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client.openmetrics.exposition import generate_latest as generate_latest_openmetrics
import time
import logging
from typing import Callable
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

from app.core.config import settings

logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

PREDICTION_COUNT = Counter(
    'predictions_total',
    'Total predictions made',
    ['crop_type', 'result']
)

PREDICTION_DURATION = Histogram(
    'prediction_duration_seconds',
    'Prediction duration in seconds',
    ['crop_type']
)

ACTIVE_USERS = Gauge(
    'active_users',
    'Number of active users'
)

MODEL_VERSION = Gauge(
    'model_version',
    'Current model version',
    ['version']
)

def setup_monitoring(app: FastAPI):
    """Setup monitoring for the FastAPI application"""
    
    # Setup Sentry if DSN is provided
    if settings.SENTRY_DSN:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            integrations=[FastApiIntegration()],
            traces_sample_rate=0.1,
            environment=settings.ENVIRONMENT if hasattr(settings, 'ENVIRONMENT') else 'development'
        )
        logger.info("Sentry monitoring initialized")
    
    # Add middleware for request metrics
    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next: Callable):
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Record metrics
        duration = time.time() - start_time
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        REQUEST_DURATION.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(duration)
        
        return response
    
    # Add metrics endpoint
    @app.get("/metrics")
    async def metrics():
        """Prometheus metrics endpoint"""
        return generate_latest()
    
    @app.get("/metrics/openmetrics")
    async def metrics_openmetrics():
        """OpenMetrics format metrics endpoint"""
        return generate_latest_openmetrics()
    
    logger.info("Monitoring setup completed")

def record_prediction(crop_type: str, result: str, duration: float):
    """Record prediction metrics"""
    PREDICTION_COUNT.labels(crop_type=crop_type, result=result).inc()
    PREDICTION_DURATION.labels(crop_type=crop_type).observe(duration)

def update_model_version(version: str):
    """Update model version metric"""
    MODEL_VERSION.labels(version=version).set(1)

def update_active_users(count: int):
    """Update active users metric"""
    ACTIVE_USERS.set(count) 