import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_application_service, get_current_user
from app.schemas.user import UserResponse
from app.schemas.application import (
    ApplicationCreate,
    ApplicationListResponse,
    ApplicationResponse,
    ApplicationUpdate,
    ActivityLogResponse,
)
from app.services.application_service import (
    ApplicationService,
    ApplicationNotFoundError,
    ApplicationValidationError,
    ApplicationServiceError,
)
from app.services.resume_service import ResumeNotFoundError, ResumePermissionError

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=ApplicationListResponse)
def list_applications(
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    source: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> ApplicationListResponse:
    items, total = app_service.list_applications(
        user_id=current_user.id,
        search=search,
        status=status_filter,
        priority=priority,
        source=source,
        tag=tag,
        skip=skip,
        limit=limit,
    )
    return ApplicationListResponse(
        items=[ApplicationResponse.model_validate(a) for a in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> ApplicationResponse:
    try:
        app = app_service.create_application(
            user_id=current_user.id,
            company=payload.company,
            title=payload.title,
            status=payload.status,
            priority=payload.priority,
            source=payload.source,
            url=payload.url,
            salary_range=payload.salary_range,
            notes=payload.notes,
            resume_id=payload.resume_id,
            applied_at=payload.applied_at,
            tags=payload.tags,
        )
        return ApplicationResponse.model_validate(app)
    except ApplicationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except (ResumeNotFoundError, ResumePermissionError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: uuid.UUID,
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> ApplicationResponse:
    try:
        app = app_service.get_application(application_id, current_user.id)
        return ApplicationResponse.model_validate(app)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> ApplicationResponse:
    # Only pass non-None fields from payload for partial updates
    update_fields = payload.model_dump(exclude_none=True, exclude={"tags"})

    try:
        app = app_service.update_application(
            application_id=application_id,
            user_id=current_user.id,
            tags=payload.tags,  # None means "don't touch tags"; [] means "clear all"
            **update_fields,
        )
        return ApplicationResponse.model_validate(app)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ApplicationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except (ResumeNotFoundError, ResumePermissionError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: uuid.UUID,
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> None:
    try:
        app_service.delete_application(application_id, current_user.id)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/{application_id}/activity", response_model=list[ActivityLogResponse])
def get_application_activity(
    application_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=200),
    current_user: UserResponse = Depends(get_current_user),
    app_service: ApplicationService = Depends(get_application_service),
) -> list[ActivityLogResponse]:
    # Verify the application belongs to the user first
    try:
        app_service.get_application(application_id, current_user.id)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    logs = app_service.list_activities(current_user.id, application_id, limit)
    return [ActivityLogResponse.model_validate(log) for log in logs]
