import uuid
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.resume import Resume
from app.repositories.resume_repository import ResumeRepository
from app.services.storage_service import StorageService
from app.ai.services.parsing_service import ParsingService


class ResumeServiceError(Exception):
    """Base exception for resume service errors."""
    pass


class ResumeNotFoundError(ResumeServiceError):
    """Raised when a resume is not found."""
    pass


class ResumeValidationError(ResumeServiceError):
    """Raised when resume validation fails (size, type, etc.)."""
    pass


class ResumePermissionError(ResumeServiceError):
    """Raised when a user attempts to access a resume they do not own."""
    pass


class ResumeService:
    def __init__(self, db: Session, storage_service: StorageService) -> None:
        self.repo = ResumeRepository(db)
        self.storage = storage_service
        self.parsing_service = ParsingService()

    def list_resumes(self, user_id: uuid.UUID) -> list[Resume]:
        return self.repo.get_by_user_id(user_id)

    def get_resume(self, resume_id: uuid.UUID, user_id: uuid.UUID) -> Resume:
        resume = self.repo.get_by_id(resume_id)
        if resume is None:
            raise ResumeNotFoundError("Resume not found")
        if resume.user_id != user_id:
            raise ResumePermissionError("You do not have permission to access this resume")
        return resume

    def upload_resume(
        self,
        user_id: uuid.UUID,
        filename: str,
        content: bytes,
        mime_type: str,
    ) -> Resume:
        # Validate size
        if len(content) > settings.max_upload_size_bytes:
            raise ResumeValidationError(
                f"File size exceeds maximum limit of {settings.max_upload_size_mb}MB"
            )

        # Validate extension
        import os
        ext = os.path.splitext(filename)[1].lower()
        if ext not in settings.allowed_extensions:
            raise ResumeValidationError(
                f"File extension {ext} not allowed. Supported formats: {settings.allowed_upload_extensions}"
            )

        resume_id = uuid.uuid4()
        # Save to storage
        try:
            file_path = self.storage.save_file(
                user_id=str(user_id),
                file_id=str(resume_id),
                content=content,
                filename=filename,
            )
        except Exception as exc:
            raise ResumeServiceError(f"Failed to write file to storage: {exc}") from exc

        # Save to database
        try:
            resume = self.repo.create(
                user_id=user_id,
                filename=filename,
                file_path=file_path,
                size_bytes=len(content),
                mime_type=mime_type,
            )
            # Override id with the same UUID used in filename
            resume.id = resume_id
            self.repo.db.commit()
            return resume
        except Exception as exc:
            # Cleanup storage on DB failure
            self.storage.delete_file(file_path)
            raise ResumeServiceError(f"Failed to save resume metadata: {exc}") from exc

    def rename_resume(
        self,
        resume_id: uuid.UUID,
        user_id: uuid.UUID,
        new_filename: str,
    ) -> Resume:
        resume = self.get_resume(resume_id, user_id)
        if not new_filename.strip():
            raise ResumeValidationError("Filename cannot be empty")
        
        # Preserve original extension if new filename doesn't have it
        import os
        orig_ext = os.path.splitext(resume.filename)[1].lower()
        new_ext = os.path.splitext(new_filename)[1].lower()
        if orig_ext and not new_ext:
            new_filename = f"{new_filename}{orig_ext}"

        return self.repo.rename(resume, new_filename)

    def delete_resume(self, resume_id: uuid.UUID, user_id: uuid.UUID) -> None:
        resume = self.get_resume(resume_id, user_id)
        # Delete from storage first
        self.storage.delete_file(resume.file_path)
        # Delete from database
        self.repo.delete(resume)
