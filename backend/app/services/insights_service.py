from datetime import UTC, datetime, timedelta
from sqlalchemy import func, select, and_
from sqlalchemy.orm import Session

from app.models.application import Application


class InsightsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_stats(self, user_id: str) -> dict:
        base = and_(Application.user_id == user_id, Application.is_deleted == False)

        total = self.db.scalar(select(func.count()).where(base)) or 0

        # Active: not wishlist/rejected/offer
        active = self.db.scalar(
            select(func.count()).where(
                base,
                Application.status.in_(["applied", "assessment", "interview", "hr_round"])
            )
        ) or 0

        offers = self.db.scalar(select(func.count()).where(base, Application.status == "offer")) or 0
        rejections = self.db.scalar(select(func.count()).where(base, Application.status == "rejected")) or 0
        wishlist = self.db.scalar(select(func.count()).where(base, Application.status == "wishlist")) or 0

        # Applications this week
        week_ago = datetime.now(UTC) - timedelta(days=7)
        this_week = self.db.scalar(
            select(func.count()).where(base, Application.created_at >= week_ago)
        ) or 0

        # Response rate = (total - wishlist - rejected with 0 activity) / total applied
        applied_count = total - wishlist
        response_rate = round((active + offers + rejections) / applied_count * 100, 1) if applied_count > 0 else 0

        # Companies applied to
        companies_count = self.db.scalar(
            select(func.count(func.distinct(Application.company))).where(base)
        ) or 0

        # Status breakdown
        status_rows = self.db.execute(
            select(Application.status, func.count()).where(base).group_by(Application.status)
        ).all()
        status_breakdown = {row[0]: row[1] for row in status_rows}

        # Source breakdown
        source_rows = self.db.execute(
            select(Application.source, func.count()).where(base).group_by(Application.source)
        ).all()
        source_breakdown = {row[0]: row[1] for row in source_rows}

        return {
            "total": total,
            "active": active,
            "offers": offers,
            "rejections": rejections,
            "wishlist": wishlist,
            "this_week": this_week,
            "response_rate": response_rate,
            "companies_count": companies_count,
            "status_breakdown": status_breakdown,
            "source_breakdown": source_breakdown,
        }
