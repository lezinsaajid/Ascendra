"""Domain enums shared across models, schemas, and services."""

import enum


class ApplicationStatus(str, enum.Enum):
    WISHLIST = "WISHLIST"
    APPLIED = "APPLIED"
    ASSESSMENT = "ASSESSMENT"
    INTERVIEW = "INTERVIEW"
    HR_ROUND = "HR_ROUND"
    OFFER = "OFFER"
    REJECTED = "REJECTED"


class JobSource(str, enum.Enum):
    LINKEDIN = "LINKEDIN"
    INDEED = "INDEED"
    GLASSDOOR = "GLASSDOOR"
    COMPANY_WEBSITE = "COMPANY_WEBSITE"
    REFERRAL = "REFERRAL"
    RECRUITER = "RECRUITER"
    OTHER = "OTHER"


class Priority(str, enum.Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ActivityType(str, enum.Enum):
    CREATED = "CREATED"
    UPDATED = "UPDATED"
    STATUS_CHANGED = "STATUS_CHANGED"
    DELETED = "DELETED"
    RESTORED = "RESTORED"
