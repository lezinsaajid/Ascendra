import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.db.session import get_db
from app.schemas.user import UserResponse
from app.services.auth_service import AuthError, AuthService
from app.services.storage_service import StorageService
from app.services.resume_service import ResumeService
from app.services.application_service import ApplicationService
from app.services.insights_service import InsightsService
from app.ai.services.parsing_service import ParsingService

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_storage_service() -> StorageService:
    return StorageService(settings.upload_dir)


def get_resume_service(
    db: Session = Depends(get_db),
    storage_service: StorageService = Depends(get_storage_service),
) -> ResumeService:
    return ResumeService(db, storage_service)


def get_application_service(
    db: Session = Depends(get_db),
    resume_service: ResumeService = Depends(get_resume_service),
) -> ApplicationService:
    return ApplicationService(db, resume_service)


def get_insights_service(db: Session = Depends(get_db)) -> InsightsService:
    return InsightsService(db)


def get_parsing_service() -> ParsingService:
    return ParsingService()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> uuid.UUID:
    if credentials is None or credentials.credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        return decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_current_user(
    user_id: uuid.UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    try:
        return auth_service.get_current_user(user_id)
    except AuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
