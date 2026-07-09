from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.resume import Resume
    from app.models.activity_log import ActivityLog


class ApplicationTag(Base):
    __tablename__ = "application_tags"

    application_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("applications.id", ondelete="CASCADE"), primary_key=True
    )
    tag: Mapped[str] = mapped_column(String(100), primary_key=True)

    application: Mapped["Application"] = relationship("Application", back_populates="tags")


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    company: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Statuses: wishlist, applied, assessment, interview, hr_round, offer, rejected
    status: Mapped[str] = mapped_column(String(50), default="wishlist", nullable=False)
    # Priorities: high, medium, low
    priority: Mapped[str] = mapped_column(String(50), default="medium", nullable=False)
    # Sources: linkedin, indeed, glassdoor, company_website, referral, recruiter, other
    source: Mapped[str] = mapped_column(String(50), default="other", nullable=False)
    
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    salary_range: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    resume_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User", back_populates="applications")
    resume: Mapped["Resume"] = relationship("Resume")
    tags: Mapped[list["ApplicationTag"]] = relationship(
        "ApplicationTag",
        back_populates="application",
        cascade="all, delete-orphan",
        lazy="joined",
    )
    activity_logs: Mapped[list["ActivityLog"]] = relationship(
        "ActivityLog",
        back_populates="application",
        cascade="all, delete-orphan",
    )
