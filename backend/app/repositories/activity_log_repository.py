import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.activity_log import ActivityLog


class ActivityLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_logs(
        self,
        user_id: uuid.UUID,
        application_id: uuid.UUID | None = None,
        limit: int = 50,
    ) -> list[ActivityLog]:
        filters = [ActivityLog.user_id == user_id]
        if application_id:
            filters.append(ActivityLog.application_id == application_id)
        
        statement = (
            select(ActivityLog)
            .where(*filters)
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def create(
        self,
        user_id: uuid.UUID,
        application_id: uuid.UUID | None,
        activity_type: str,
        description: str,
        metadata: dict | None = None,
    ) -> ActivityLog:
        log = ActivityLog(
            user_id=user_id,
            application_id=application_id,
            activity_type=activity_type,
            description=description,
            event_metadata=metadata,
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
