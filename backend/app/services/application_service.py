import uuid
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.application import Application
from app.repositories.application_repository import ApplicationRepository
from app.repositories.activity_log_repository import ActivityLogRepository
from app.services.resume_service import ResumeService


class ApplicationServiceError(Exception):
    """Base exception for application service errors."""
    pass


class ApplicationNotFoundError(ApplicationServiceError):
    """Raised when an application is not found."""
    pass


class ApplicationValidationError(ApplicationServiceError):
    """Raised when validation fails."""
    pass


# Constant validators
VALID_STATUSES = {"wishlist", "applied", "assessment", "interview", "hr_round", "offer", "rejected"}
VALID_PRIORITIES = {"high", "medium", "low"}
VALID_SOURCES = {"linkedin", "indeed", "glassdoor", "company_website", "referral", "recruiter", "other"}


class ApplicationService:
    def __init__(self, db: Session, resume_service: ResumeService) -> None:
        self.repo = ApplicationRepository(db)
        self.activity_repo = ActivityLogRepository(db)
        self.resume_service = resume_service

    def get_application(self, application_id: uuid.UUID, user_id: uuid.UUID) -> Application:
        app = self.repo.get_by_id(application_id)
        if app is None or app.user_id != user_id:
            raise ApplicationNotFoundError("Job application not found")
        return app

    def list_applications(
        self,
        user_id: uuid.UUID,
        search: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        source: str | None = None,
        tag: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Application], int]:
        return self.repo.list_applications(
            user_id=user_id,
            search=search,
            status=status,
            priority=priority,
            source=source,
            tag=tag,
            skip=skip,
            limit=limit,
        )

    def create_application(
        self,
        user_id: uuid.UUID,
        company: str,
        title: str,
        status: str = "wishlist",
        priority: str = "medium",
        source: str = "other",
        url: str | None = None,
        salary_range: str | None = None,
        notes: str | None = None,
        resume_id: uuid.UUID | None = None,
        applied_at: datetime | None = None,
        tags: list[str] | None = None,
    ) -> Application:
        # Validate values
        status = status.lower()
        priority = priority.lower()
        source = source.lower()

        if status not in VALID_STATUSES:
            raise ApplicationValidationError(f"Invalid status: {status}")
        if priority not in VALID_PRIORITIES:
            raise ApplicationValidationError(f"Invalid priority: {priority}")
        if source not in VALID_SOURCES:
            raise ApplicationValidationError(f"Invalid source: {source}")

        if not company.strip():
            raise ApplicationValidationError("Company name is required")
        if not title.strip():
            raise ApplicationValidationError("Job title is required")

        # Validate resume owner if resume_id is set
        if resume_id:
            # Raises error if resume doesn't exist/belong to user
            self.resume_service.get_resume(resume_id, user_id)

        app = self.repo.create(
            user_id=user_id,
            company=company.strip(),
            title=title.strip(),
            status=status,
            priority=priority,
            source=source,
            url=url,
            salary_range=salary_range,
            notes=notes,
            resume_id=resume_id,
            applied_at=applied_at,
        )

        if tags:
            self.repo.set_tags(app, tags)

        # Log activity
        self.activity_repo.create(
            user_id=user_id,
            application_id=app.id,
            activity_type="application_created",
            description=f"Created application for {title} at {company}",
        )

        return app

    def update_application(
        self,
        application_id: uuid.UUID,
        user_id: uuid.UUID,
        tags: list[str] | None = None,
        **kwargs,
    ) -> Application:
        app = self.get_application(application_id, user_id)
        
        # Keep track of old state to create descriptive logs
        changes = []
        metadata = {}

        if "status" in kwargs:
            new_status = kwargs["status"].lower()
            if new_status not in VALID_STATUSES:
                raise ApplicationValidationError(f"Invalid status: {new_status}")
            if new_status != app.status:
                changes.append(f"Moved stage from '{app.status}' to '{new_status}'")
                metadata["old_status"] = app.status
                metadata["new_status"] = new_status
                kwargs["status"] = new_status

        if "priority" in kwargs:
            new_priority = kwargs["priority"].lower()
            if new_priority not in VALID_PRIORITIES:
                raise ApplicationValidationError(f"Invalid priority: {new_priority}")
            if new_priority != app.priority:
                changes.append(f"Updated priority from '{app.priority}' to '{new_priority}'")
                kwargs["priority"] = new_priority

        if "source" in kwargs:
            new_source = kwargs["source"].lower()
            if new_source not in VALID_SOURCES:
                raise ApplicationValidationError(f"Invalid source: {new_source}")
            if new_source != app.source:
                changes.append(f"Updated source from '{app.source}' to '{new_source}'")
                kwargs["source"] = new_source

        if "resume_id" in kwargs:
            new_resume_id = kwargs["resume_id"]
            if new_resume_id != app.resume_id:
                if new_resume_id:
                    resume = self.resume_service.get_resume(new_resume_id, user_id)
                    changes.append(f"Linked resume '{resume.filename}'")
                else:
                    changes.append("Unlinked resume")

        # Handle simple updates
        if "company" in kwargs and not kwargs["company"].strip():
            raise ApplicationValidationError("Company name is required")
        if "title" in kwargs and not kwargs["title"].strip():
            raise ApplicationValidationError("Job title is required")

        app = self.repo.update(app, **kwargs)

        if tags is not None:
            # Get current tags as list of strings
            current_tags = [t.tag for t in app.tags]
            # Compare
            if sorted(current_tags) != sorted(tags):
                self.repo.set_tags(app, tags)
                changes.append(f"Updated tags to: {', '.join(tags)}")

        # Log activities if changes occurred
        if changes:
            self.activity_repo.create(
                user_id=user_id,
                application_id=app.id,
                activity_type="application_updated",
                description=" | ".join(changes),
                metadata=metadata if metadata else None,
            )

        return app

    def delete_application(self, application_id: uuid.UUID, user_id: uuid.UUID) -> None:
        app = self.get_application(application_id, user_id)
        
        # Soft delete
        self.repo.soft_delete(app)

        # Log activity
        self.activity_repo.create(
            user_id=user_id,
            application_id=app.id,
            activity_type="application_deleted",
            description=f"Archived application for {app.title} at {app.company}",
        )

    def list_activities(
        self,
        user_id: uuid.UUID,
        application_id: uuid.UUID | None = None,
        limit: int = 50,
    ):
        return self.activity_repo.list_logs(user_id, application_id, limit)
