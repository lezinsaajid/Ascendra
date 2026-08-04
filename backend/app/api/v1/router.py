from fastapi import APIRouter

from app.api.v1 import applications, auth, health, insights, parsing, resumes

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["resumes"])
api_router.include_router(applications.router, prefix="/applications", tags=["applications"])
api_router.include_router(insights.router, prefix="/insights", tags=["insights"])
api_router.include_router(parsing.router, prefix="/parsing", tags=["parsing"])
