from fastapi import APIRouter

from app.api.v1 import applications, auth, health, insights, parsing, resumes

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(health.router, tags=["health"])
api_router.include_router(resumes.router, tags=["resumes"])
api_router.include_router(applications.router, tags=["applications"])
api_router.include_router(insights.router, tags=["insights"])
api_router.include_router(parsing.router, tags=["parsing"])
