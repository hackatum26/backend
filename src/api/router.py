from fastapi import APIRouter

from src.api.v1.endpoints import health, users, fileupload

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(fileupload.router)
