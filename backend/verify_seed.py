"""
Quick verification script to check seeded data.
"""

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.application import Application
from app.models.resume import Resume
from app.models.activity_log import ActivityLog


def verify_seed():
    db: Session = SessionLocal()
    
    try:
        # Check user
        user = db.query(User).filter(User.email == "miya@gmail.com").first()
        if user:
            print(f"✅ User found: {user.email} ({user.full_name})")
        else:
            print("❌ User not found")
            return
        
        # Check resumes
        resumes = db.query(Resume).filter(Resume.user_id == user.id).all()
        print(f"✅ Resumes: {len(resumes)}")
        for resume in resumes:
            print(f"   - {resume.filename}")
        
        # Check applications
        applications = db.query(Application).filter(Application.user_id == user.id).all()
        print(f"✅ Applications: {len(applications)}")
        
        status_counts = {}
        for app in applications:
            status_counts[app.status] = status_counts.get(app.status, 0) + 1
        
        print("\nApplication distribution:")
        for status, count in sorted(status_counts.items()):
            print(f"   {status}: {count}")
        
        # Check activity logs
        activity_logs = db.query(ActivityLog).filter(ActivityLog.user_id == user.id).all()
        print(f"\n✅ Activity logs: {len(activity_logs)}")
        
        # Sample application details
        print("\nSample applications:")
        for app in applications[:5]:
            print(f"   - {app.company} | {app.title} | {app.status}")
        
    finally:
        db.close()


if __name__ == "__main__":
    verify_seed()
