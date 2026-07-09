import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.resume import Resume


class ResumeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, resume_id: uuid.UUID) -> Resume | None:
        return self.db.get(Resume, resume_id)

    def get_by_user_id(self, user_id: uuid.UUID) -> list[Resume]:
        statement = select(Resume).where(Resume.user_id == user_id).order_by(Resume.created_at.desc())
        return list(self.db.scalars(statement).all())

    def create(
        self,
        user_id: uuid.UUID,
        filename: str,
        file_path: str,
        size_bytes: int,
        mime_type: str,
    ) -> Resume:
        resume = Resume(
            user_id=user_id,
            filename=filename,
            file_path=file_path,
            size_bytes=size_bytes,
            mime_type=mime_type,
        )
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def rename(self, resume: Resume, new_filename: str) -> Resume:
        resume.filename = new_filename
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def delete(self, resume: Resume) -> None:
        self.db.delete(resume)
        self.db.commit()
