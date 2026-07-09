from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user, get_insights_service
from app.schemas.user import UserResponse
from app.services.insights_service import InsightsService

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/stats")
def get_stats(
    current_user: UserResponse = Depends(get_current_user),
    insights_service: InsightsService = Depends(get_insights_service),
) -> dict:
    return insights_service.get_stats(current_user.id)
