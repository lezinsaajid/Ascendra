import uuid
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status
from fastapi.responses import FileResponse

from app.core.dependencies import get_current_user, get_resume_service
from app.schemas.user import UserResponse
from app.schemas.resume import ResumeResponse, ResumeRenameRequest
from app.services.resume_service import (
    ResumeService,
    ResumeNotFoundError,
    ResumePermissionError,
    ResumeValidationError,
    ResumeServiceError,
)

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> ResumeResponse:
    content = await file.read()
    try:
        resume = resume_service.upload_resume(
            user_id=current_user.id,
            filename=file.filename or "resume.pdf",
            content=content,
            mime_type=file.content_type or "application/octet-stream",
        )
        return ResumeResponse.model_validate(resume)
    except ResumeValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ResumeServiceError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc


@router.get("", response_model=list[ResumeResponse])
def list_resumes(
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> list[ResumeResponse]:
    resumes = resume_service.list_resumes(current_user.id)
    return [ResumeResponse.model_validate(r) for r in resumes]


@router.get("/{resume_id}/download")
def download_resume(
    resume_id: uuid.UUID,
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> FileResponse:
    try:
        resume = resume_service.get_resume(resume_id, current_user.id)
        file_path = resume_service.storage.get_file_path(resume.file_path)
        if not file_path.exists() or not file_path.is_file():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume file not found on storage server",
            )
        return FileResponse(
            path=file_path,
            filename=resume.filename,
            media_type=resume.mime_type,
        )
    except ResumeNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ResumePermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@router.get("/{resume_id}/parse")
def parse_resume(
    resume_id: uuid.UUID,
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> dict:
    try:
        resume = resume_service.get_resume(resume_id, current_user.id)
        file_path = resume_service.storage.get_file_path(resume.file_path)
        
        if not file_path.exists() or not file_path.is_file():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume file not found on storage server",
            )
        
        # Read file content
        with open(file_path, 'rb') as f:
            content = f.read()
        
        # Parse resume
        parsed_data = resume_service.parsing_service.parse_resume(
            file_path=str(file_path),
            content=content,
            mime_type=resume.mime_type
        )
        
        return parsed_data
    except ResumeNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ResumePermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse resume: {str(exc)}"
        ) from exc


@router.patch("/{resume_id}", response_model=ResumeResponse)
def rename_resume(
    resume_id: uuid.UUID,
    payload: ResumeRenameRequest,
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> ResumeResponse:
    try:
        resume = resume_service.rename_resume(resume_id, current_user.id, payload.filename)
        return ResumeResponse.model_validate(resume)
    except ResumeNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ResumePermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ResumeValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: uuid.UUID,
    current_user: UserResponse = Depends(get_current_user),
    resume_service: ResumeService = Depends(get_resume_service),
) -> None:
    try:
        resume_service.delete_resume(resume_id, current_user.id)
    except ResumeNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ResumePermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
