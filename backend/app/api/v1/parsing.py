from fastapi import APIRouter, Depends

from app.ai.services.parsing_service import ParsingService
from app.core.dependencies import get_parsing_service
from app.schemas.parsing import JobDescriptionParseRequest, JobDescriptionParseResponse

router = APIRouter(prefix="/parsing", tags=["parsing"])


@router.post("/job-description", response_model=JobDescriptionParseResponse)
def parse_job_description(
    payload: JobDescriptionParseRequest,
    parsing_service: ParsingService = Depends(get_parsing_service),
) -> JobDescriptionParseResponse:
    """Parse a job description and extract structured information."""
    parsed = parsing_service.parse_job_description(payload.job_description)
    return JobDescriptionParseResponse(**parsed)
