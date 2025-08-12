from fastapi import APIRouter
from app.api.v1.endpoints import predictions, users, health, model

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(model.router, prefix="/model", tags=["model"]) 