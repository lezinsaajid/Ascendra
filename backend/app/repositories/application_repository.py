import uuid
from datetime import datetime
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import Session
from app.models.application import Application, ApplicationTag


class ApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, application_id: uuid.UUID) -> Application | None:
        statement = select(Application).where(
            and_(Application.id == application_id, Application.is_deleted == False)
        )
        return self.db.scalar(statement)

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
        filters = [Application.user_id == user_id, Application.is_deleted == False]

        if status:
            filters.append(Application.status == status)
        if priority:
            filters.append(Application.priority == priority)
        if source:
            filters.append(Application.source == source)

        if search:
            search_pattern = f"%{search}%"
            filters.append(
                or_(
                    Application.company.ilike(search_pattern),
                    Application.title.ilike(search_pattern),
                    Application.notes.ilike(search_pattern),
                )
            )

        # Base statement
        stmt = select(Application).where(and_(*filters))

        # Join tag if filtering by tag
        if tag:
            stmt = stmt.join(Application.tags).where(ApplicationTag.tag.ilike(tag))

        # Count query
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(count_stmt) or 0

        # Fetch offset and limit (sorted by updated_at descending or status)
        stmt = stmt.order_by(Application.updated_at.desc()).offset(skip).limit(limit)
        results = list(self.db.scalars(stmt).unique().all())

        return results, total

    def create(
        self,
        user_id: uuid.UUID,
        company: str,
        title: str,
        status: str,
        priority: str,
        source: str,
        url: str | None = None,
        salary_range: str | None = None,
        notes: str | None = None,
        resume_id: uuid.UUID | None = None,
        applied_at: datetime | None = None,
    ) -> Application:
        application = Application(
            user_id=user_id,
            company=company,
            title=title,
            status=status,
            priority=priority,
            source=source,
            url=url,
            salary_range=salary_range,
            notes=notes,
            resume_id=resume_id,
            applied_at=applied_at,
        )
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def update(self, application: Application, **kwargs) -> Application:
        for key, value in kwargs.items():
            if hasattr(application, key):
                setattr(application, key, value)
        self.db.commit()
        self.db.refresh(application)
        return application

    def soft_delete(self, application: Application) -> None:
        application.is_deleted = True
        self.db.commit()

    def set_tags(self, application: Application, tags: list[str]) -> None:
        # Clear existing tags
        application.tags = []
        self.db.commit()

        # Add new tags
        for t in tags:
            tag_val = t.strip()
            if tag_val:
                tag_obj = ApplicationTag(application_id=application.id, tag=tag_val)
                application.tags.append(tag_obj)
        self.db.commit()
        self.db.refresh(application)
