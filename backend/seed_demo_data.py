"""
Seed script to populate the database with realistic demo data for MVP.
Creates user miya@gmail.com with 22 job applications across different stages.
"""

import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal, engine, Base
from app.models.activity_log import ActivityLog
from app.models.application import Application, ApplicationTag
from app.models.resume import Resume
from app.models.user import User


def seed_database():
    """Populate the database with demo data."""
    print("Starting database seed...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    try:
        # Check if user already exists and delete to re-seed
        existing_user = db.query(User).filter(User.email == "miya@gmail.com").first()
        if existing_user:
            print("User miya@gmail.com already exists. Deleting and re-seeding...")
            db.delete(existing_user)
            db.commit()
        
        # Create user
        print("Creating user...")
        user = User(
            email="miya@gmail.com",
            password_hash=hash_password("miya1234"),
            full_name="Miya Sharma"
        )
        db.add(user)
        db.flush()
        
        # Create resumes
        print("Creating resumes...")
        resumes = {}
        resume_data = [
            {
                "filename": "PM_Resume_v1.pdf",
                "file_path": "/uploads/resumes/pm_resume_v1.pdf",
                "size_bytes": 245000,
                "mime_type": "application/pdf"
            },
            {
                "filename": "PM_Resume_v2.pdf",
                "file_path": "/uploads/resumes/pm_resume_v2.pdf",
                "size_bytes": 258000,
                "mime_type": "application/pdf"
            },
            {
                "filename": "Product_Analytics_Resume.pdf",
                "file_path": "/uploads/resumes/product_analytics_resume.pdf",
                "size_bytes": 231000,
                "mime_type": "application/pdf"
            },
            {
                "filename": "General_Tech_Resume.pdf",
                "file_path": "/uploads/resumes/general_tech_resume.pdf",
                "size_bytes": 267000,
                "mime_type": "application/pdf"
            }
        ]
        
        for i, resume_info in enumerate(resume_data):
            resume = Resume(
                user_id=user.id,
                **resume_info
            )
            db.add(resume)
            db.flush()
            resumes[f"resume_{i+1}"] = resume
        
        # Create applications with realistic data
        print("Creating job applications...")
        now = datetime.now(ZoneInfo("Asia/Kolkata"))
        
        applications_data = [
            # WISHLIST (2 applications)
            {
                "company": "Zamp",
                "title": "Associate Product Manager",
                "status": "WISHLIST",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://zamp.careers/apm",
                "salary_range": "25-35 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Priya Narayan (priya@zamp.com)

JOB DESCRIPTION:
Zamp is looking for an Associate Product Manager to join their growing product team. You'll work on core payments infrastructure products, collaborating with engineering and design teams. Key responsibilities include gathering requirements, defining product roadmap, and driving feature execution.

REQUIREMENTS:
- 1-2 years of product experience
- Strong analytical skills
- Experience with fintech products preferred
- Excellent communication skills

PERSONAL NOTES:
Interesting fintech startup in payments infrastructure. Series B company with strong backing. Would be great to work on core product team. Their tech stack is modern and they have a great product culture. Need to research more about their payment gateway solutions.

STATUS HISTORY:
- Added to wishlist: Today

FOLLOW UPS:
None yet""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": None,
                "created_at": now - timedelta(days=1),
                "tags": ["fintech", "startup"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 1}
                ]
            },
            {
                "company": "BrowserStack",
                "title": "Product Intern",
                "status": "WISHLIST",
                "priority": "MEDIUM",
                "source": "COMPANY_WEBSITE",
                "url": "https://browserstack.com/careers/product-intern",
                "salary_range": "15-20 LPA",
                "notes": """LOCATION: Mumbai, India (Remote Option Available)

RECRUITER: Not yet contacted

JOB DESCRIPTION:
BrowserStack offers a 6-month product internship program where you'll work on their testing and developer tools platform. You'll be involved in user research, feature ideation, and working closely with cross-functional teams.

REQUIREMENTS:
- Currently pursuing or recently graduated
- Strong interest in product management
- Basic understanding of web technologies
- Excellent problem-solving skills

PERSONAL NOTES:
Great product company with strong engineering culture. Internship could lead to full-time opportunity. Their developer tools are widely used and respected. Need to prepare for technical rounds - should brush up on API concepts and testing methodologies. Remote option is a plus.

STATUS HISTORY:
- Added to wishlist: 3 days ago

FOLLOW UPS:
None yet""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": None,
                "created_at": now - timedelta(days=3),
                "tags": ["internship", "s"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 3}
                ]
            },
            
            # APPLIED (6 applications)
            {
                "company": "Razorpay",
                "title": "Product Analyst",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://razorpay.com/careers/product-analyst",
                "salary_range": "20-28 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Ankit Sharma (ankit.sharma@razorpay.com)

JOB DESCRIPTION:
Razorpay is seeking a Product Analyst to join their analytics team. You'll work on product metrics, user behavior analysis, and provide data-driven insights to shape product decisions. Role involves SQL analysis, dashboard creation, and working closely with product managers.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong SQL and data visualization skills
- Experience with product analytics tools
- Understanding of fintech domain

PERSONAL NOTES:
Applied through LinkedIn. Strong match for my analytics background. Their product culture is excellent and they work on cutting-edge payment solutions. Followed up with HR on email to express strong interest. Waiting for recruiter screening call.

STATUS HISTORY:
- Added to wishlist: 15 days ago
- Applied on LinkedIn: 12 days ago
- Follow-up email sent: 5 days ago

FOLLOW UPS:
- Sent follow-up email to Ankit Sharma
- Connected with current Razorpay employee on LinkedIn for insights""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=12),
                "created_at": now - timedelta(days=15),
                "tags": ["fintech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 15},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 12},
                    {"type": "UPDATED", "desc": "Followed up with HR", "days_offset": 5}
                ]
            },
            {
                "company": "Swiggy",
                "title": "Associate Product Manager",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "REFERRAL",
                "url": "https://swiggy.com/careers/apm",
                "salary_range": "30-40 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Neha Kapoor (neha.kapoor@swiggy.com)

JOB DESCRIPTION:
Swiggy's APM program focuses on building future product leaders. You'll work on food delivery, quick commerce, or Instamart. Role involves end-to-end product ownership, working with engineering, design, and business teams.

REQUIREMENTS:
- 0-2 years of product experience
- Strong problem-solving skills
- Data-driven approach to product decisions
- Passion for building products at scale

PERSONAL NOTES:
Referred by college senior Rahul who works there as Senior PM. Quick commerce space is exciting and Swiggy is a market leader. Awaiting recruiter call - senior mentioned they're actively hiring for APM batch. This would be an amazing opportunity to work on high-impact products.

STATUS HISTORY:
- Added to wishlist: 10 days ago
- Applied through referral: 8 days ago
- Referral confirmed by Rahul: 7 days ago

FOLLOW UPS:
- Rahul confirmed referral was submitted successfully
- Waiting for Neha Kapoor to reach out for initial screening""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=8),
                "created_at": now - timedelta(days=10),
                "tags": ["food-tech", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 10},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 8},
                    {"type": "UPDATED", "desc": "Referral confirmed by senior", "days_offset": 7}
                ]
            },
            {
                "company": "Groww",
                "title": "Product Operations",
                "status": "APPLIED",
                "priority": "MEDIUM",
                "source": "WELLFOUND",
                "url": "https://wellfound.com/groww/product-ops",
                "salary_range": "18-25 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Vikram Singh (vikram@groww.in)

JOB DESCRIPTION:
Groww is looking for a Product Operations specialist to streamline product processes. You'll work on product launch coordination, user feedback management, and cross-functional team alignment. Role bridges product, engineering, and business teams.

REQUIREMENTS:
- 1-2 years of product or operations experience
- Strong organizational skills
- Experience with project management tools
- Excellent communication abilities

PERSONAL NOTES:
Investment platform growing fast in India. Product ops role would give good exposure to scaling challenges and how to manage product operations at a high-growth startup. Applied through Wellfound and got quick response. Their founder has a great vision for democratizing investing.

STATUS HISTORY:
- Added to wishlist: 7 days ago
- Applied on Wellfound: 5 days ago

FOLLOW UPS:
- Vikram Singh reached out on Wellfound with initial screening questions
- Completed initial screening questionnaire""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=5),
                "created_at": now - timedelta(days=7),
                "tags": ["fintech", "operations"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 7},
                    {"type": "STATUS_CHANGED", "desc": "Applied on Wellfound", "days_offset": 5}
                ]
            },
            {
                "company": "CRED",
                "title": "Business Analyst",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://cred.careers/business-analyst",
                "salary_range": "22-30 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Sneha Reddy (sneha@cred.club)

JOB DESCRIPTION:
CRED is hiring a Business Analyst for their premium fintech platform. You'll analyze user behavior, identify growth opportunities, and work on product analytics. Role involves deep dive analysis, A/B testing, and presenting insights to leadership.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and Python skills
- Experience with A/B testing
- Understanding of credit/fintech domain

PERSONAL NOTES:
Premium fintech with excellent product culture and design-first approach. Strong focus on data-driven decision making. Their products are beautifully designed and they have a very selective hiring process. Would love to work on their credit card and rewards products.

STATUS HISTORY:
- Added to wishlist: 4 days ago
- Applied on LinkedIn: 3 days ago

FOLLOW UPS:
- Connected with CRED data team on LinkedIn
- Waiting for recruiter response""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=3),
                "created_at": now - timedelta(days=4),
                "tags": ["fintech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 4},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 3}
                ]
            },
            {
                "company": "PhonePe",
                "title": "Product Associate",
                "status": "APPLIED",
                "priority": "MEDIUM",
                "source": "COMPANY_WEBSITE",
                "url": "https://phonepe.com/careers/product-associate",
                "salary_range": "18-24 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Karthik Rajan (karthik@phonepe.com)

JOB DESCRIPTION:
PhonePe is seeking a Product Associate for their UPI payments and financial services products. You'll work on feature definition, user research, and product execution. Role involves working with large-scale payment systems.

REQUIREMENTS:
- 0-2 years of product experience
- Understanding of payments domain
- Strong analytical skills
- Good communication abilities

PERSONAL NOTES:
Applied directly on careers page. UPI payments space is huge and PhonePe is a market leader. Good for learning product at scale - they process millions of transactions daily. Their engineering and product culture is strong. Would be great to understand how to build for Bharat.

STATUS HISTORY:
- Added to wishlist: 3 days ago
- Applied on company website: 2 days ago

FOLLOW UPS:
- Application submitted successfully
- Awaiting acknowledgment email""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=2),
                "created_at": now - timedelta(days=3),
                "tags": ["fintech", "payments"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 3},
                    {"type": "STATUS_CHANGED", "desc": "Applied on company website", "days_offset": 2}
                ]
            },
            {
                "company": "Zepto",
                "title": "Associate Product Manager",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "INSTAHYRE",
                "url": "https://zepto.com/careers/apm",
                "salary_range": "28-38 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Aditi Mehta (aditi@zepto.com)

JOB DESCRIPTION:
Zepto is hiring APMs for their quick commerce platform. You'll work on 10-minute delivery experience, supply chain optimization, or customer experience. Fast-paced environment with high impact on millions of users.

REQUIREMENTS:
- 0-2 years of product experience
- Strong execution skills
- Comfort with ambiguity
- Data-driven decision making

PERSONAL NOTES:
Quick commerce leader in India. Fast-paced environment with incredible growth. Applied through Instahyre, recruiter Aditi reached out same day - shows they're hiring aggressively. This would be intense but amazing learning. 10-minute delivery is such a hard problem to solve at scale.

STATUS HISTORY:
- Added to wishlist: 2 days ago
- Applied on Instahyre: 1 day ago
- Recruiter reached out: Today

FOLLOW UPS:
- Aditi Mehta called to discuss the role
- Initial screening call scheduled for tomorrow""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=1),
                "created_at": now - timedelta(days=2),
                "tags": ["quick-commerce", "startup"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 2},
                    {"type": "STATUS_CHANGED", "desc": "Applied on Instahyre", "days_offset": 1},
                    {"type": "UPDATED", "desc": "Recruiter reached out on phone", "days_offset": 0}
                ]
            },
            
            # ASSESSMENT/SCREENING (4 applications)
            {
                "company": "Juspay",
                "title": "Product Analyst",
                "status": "ASSESSMENT",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://juspay.com/careers/product-analyst",
                "salary_range": "20-28 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Arvind Krishnan (arvind@juspay.com)

JOB DESCRIPTION:
Juspay is hiring a Product Analyst for their UPI and payments platform. You'll analyze payment flows, identify optimization opportunities, and work on product metrics. Deep technical understanding of payments systems is valued.

REQUIREMENTS:
- 1-2 years of product/analytics experience
- Strong SQL and data analysis skills
- Understanding of UPI/payments infrastructure
- Problem-solving mindset

PERSONAL NOTES:
Completed case study assessment on payment flow optimization. The case study was challenging - had to analyze transaction failure patterns and propose solutions. Awaiting results. Technical round scheduled next week if I pass the assessment. Juspay has great engineering culture and works on critical national infrastructure.

STATUS HISTORY:
- Added to wishlist: 20 days ago
- Applied on LinkedIn: 18 days ago
- Assessment link received: 15 days ago
- Completed case study: 12 days ago
- Moved to assessment stage: 12 days ago

INTERVIEW NOTES:
Case study focused on:
- Analyzing 1M+ transaction records
- Identifying failure patterns by payment method
- Proposing UX improvements
- Estimating impact of proposed changes

FOLLOW UPS:
- Submitted case study on time
- Followed up with Arvind for timeline""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=18),
                "created_at": now - timedelta(days=20),
                "tags": ["fintech", "analytics", "assessment"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 20},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 18},
                    {"type": "UPDATED", "desc": "Assessment link received", "days_offset": 15},
                    {"type": "UPDATED", "desc": "Completed case study assessment", "days_offset": 12},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 12}
                ]
            },
            {
                "company": "Postman",
                "title": "Product Intern",
                "status": "ASSESSMENT",
                "priority": "MEDIUM",
                "source": "COMPANY_WEBSITE",
                "url": "https://postman.com/careers/product-intern",
                "salary_range": "12-18 LPA",
                "notes": """LOCATION: Bangalore, India (Hybrid)

RECRUITER: Lisa Chen (lisa@postman.com)

JOB DESCRIPTION:
Postman offers a product internship where you'll work on their API platform. You'll be involved in user research, feature definition, and working with engineering teams on API developer tools.

REQUIREMENTS:
- Currently pursuing or recently graduated
- Interest in developer tools
- Basic understanding of APIs
- Strong analytical skills

PERSONAL NOTES:
Take-home assignment on API product features. Working on it currently - need to design a new feature for their API testing suite. Due in 2 days. The assignment is well-structured and gives good insight into their product thinking process. Postman is the leader in API tools - would be amazing to learn from their team.

STATUS HISTORY:
- Added to wishlist: 12 days ago
- Applied on company website: 10 days ago
- Take-home assignment received: 7 days ago
- Moved to assessment stage: 7 days ago

INTERVIEW NOTES:
Assignment requirements:
- Design a new API testing feature
- Create user personas and use cases
- Sketch wireframes
- Write a product requirements document
- Present recommendations

FOLLOW UPS:
- Working on assignment, due in 2 days
- Clarified a few questions with Lisa""",
                "resume_id": resumes["resume_4"].id,
                "applied_at": now - timedelta(days=10),
                "created_at": now - timedelta(days=12),
                "tags": ["developer-tools", "internship", "assessment"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 12},
                    {"type": "STATUS_CHANGED", "desc": "Applied on company website", "days_offset": 10},
                    {"type": "UPDATED", "desc": "Take-home assignment received", "days_offset": 7},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 7}
                ]
            },
            {
                "company": "Freshworks",
                "title": "Product Operations",
                "status": "ASSESSMENT",
                "priority": "MEDIUM",
                "source": "LINKEDIN",
                "url": "https://freshworks.com/careers/product-ops",
                "salary_range": "16-22 LPA",
                "notes": """LOCATION: Chennai, India

RECRUITER: Deepa Lakshmi (deepa@freshworks.com)

JOB DESCRIPTION:
Freshworks is seeking a Product Operations specialist for their SaaS products. You'll work on product launches, process improvement, and cross-functional coordination across their suite of business software.

REQUIREMENTS:
- 1-2 years of product/ops experience
- Experience with SaaS products
- Strong organizational skills
- Good communication abilities

PERSONAL NOTES:
Screening call with recruiter went well. Deepa asked about my experience with cross-functional teams and how I handle competing priorities. Technical assessment pending - it's a case study on optimizing product launch processes. Freshworks has great culture and is a leader in SaaS.

STATUS HISTORY:
- Added to wishlist: 16 days ago
- Applied on LinkedIn: 14 days ago
- Screening call completed: 8 days ago
- Moved to assessment stage: 8 days ago

INTERVIEW NOTES:
Screening call discussion:
- Experience with product launches
- Cross-functional collaboration examples
- Tools used for project management
- Interest in SaaS domain

FOLLOW UPS:
- Screening call went positively
- Assessment case study received yesterday""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=14),
                "created_at": now - timedelta(days=16),
                "tags": ["s", "operations"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 16},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 14},
                    {"type": "UPDATED", "desc": "Screening call with recruiter completed", "days_offset": 8},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 8}
                ]
            },
            {
                "company": "Zoho",
                "title": "Business Analyst",
                "status": "ASSESSMENT",
                "priority": "LOW",
                "source": "COMPANY_WEBSITE",
                "url": "https://zoho.com/careers/business-analyst",
                "salary_range": "14-20 LPA",
                "notes": """LOCATION: Chennai, India

RECRUITER: Suresh Kumar (suresh@zoho.com)

JOB DESCRIPTION:
Zoho is hiring a Business Analyst for their office suite and business software. You'll analyze product usage data, identify improvement areas, and work with product teams on feature prioritization.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong analytical and reasoning skills
- Understanding of SaaS products
- Good communication skills

PERSONAL NOTES:
Online assessment scheduled for tomorrow. It's an aptitude and analytical reasoning test. Need to prepare - been practicing logical reasoning and data interpretation questions. Zoho is known for their thorough assessment process. They build great products and have strong engineering culture.

STATUS HISTORY:
- Added to wishlist: 9 days ago
- Applied on company website: 7 days ago
- Online assessment scheduled: 2 days ago
- Moved to assessment stage: 2 days ago

INTERVIEW NOTES:
Assessment details:
- 90-minute online test
- Sections: Aptitude, Logical Reasoning, Data Interpretation
- Need to score above 80th percentile to proceed
- Practice materials provided by Suresh

FOLLOW UPS:
- Assessment scheduled for tomorrow at 2 PM
- Been practicing sample questions""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=7),
                "created_at": now - timedelta(days=9),
                "tags": ["s", "analytics", "assessment"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 9},
                    {"type": "STATUS_CHANGED", "desc": "Applied on company website", "days_offset": 7},
                    {"type": "UPDATED", "desc": "Online assessment scheduled", "days_offset": 2},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 2}
                ]
            },
            
            # INTERVIEW (3 applications)
            {
                "company": "Stripe",
                "title": "Associate Product Manager",
                "status": "INTERVIEW",
                "priority": "HIGH",
                "source": "REFERRAL",
                "url": "https://stripe.com/careers/apm",
                "salary_range": "35-45 LPA",
                "notes": """LOCATION: Remote (US hours)

RECRUITER: Sarah Chen (sarah@stripe.com)

JOB DESCRIPTION:
Stripe's APM program is one of the most prestigious in tech. You'll work on their payments infrastructure, developer tools, or financial products. The role involves deep technical understanding, user empathy, and building for global scale.

REQUIREMENTS:
- 0-2 years of product experience
- Strong technical background
- Excellent communication skills
- Passion for developer tools

PERSONAL NOTES:
Dream company! First round with product manager went really well - we discussed API design patterns and developer experience. Technical product sense interview scheduled for next week with a senior PM. Stripe sets the bar for product culture and engineering excellence. This would be life-changing.

STATUS HISTORY:
- Added to wishlist: 28 days ago
- Applied through referral: 25 days ago
- Recruiter screening with Sarah: 20 days ago
- First product interview: 15 days ago
- Moved to interview stage: 15 days ago
- Technical interview scheduled: 5 days ago

INTERVIEW NOTES:
Round 1 (Product Sense):
- Discussed API design principles
- Case study on improving Stripe dashboard
- Asked about developer experience metrics
- Feedback: Strong product intuition

Round 2 (Technical Product Sense):
- Scheduled for next Tuesday
- Will focus on payments infrastructure
- Need to prepare for technical depth

FOLLOW UPS:
- Sarah provided positive feedback from Round 1
- Connected with current Stripe APM on LinkedIn for insights""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=25),
                "created_at": now - timedelta(days=28),
                "tags": ["fintech", "dream-company", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 28},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Recruiter screening call with Sarah Chen", "days_offset": 20},
                    {"type": "UPDATED", "desc": "First product interview completed", "days_offset": 15},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 15},
                    {"type": "UPDATED", "desc": "Technical product sense interview scheduled", "days_offset": 5}
                ]
            },
            {
                "company": "Microsoft",
                "title": "Product Analyst",
                "status": "INTERVIEW",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://microsoft.com/careers/product-analyst",
                "salary_range": "30-40 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Rajesh Kumar (rajesh@microsoft.com)

JOB DESCRIPTION:
Microsoft is hiring a Product Analyst for their cloud and AI products. You'll work on product metrics, user analytics, and data-driven product decisions for Azure, Microsoft 365, or AI services.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and data visualization skills
- Experience with cloud products preferred
- Excellent analytical thinking

PERSONAL NOTES:
Completed 2 rounds so far. Data analysis round involved working with a mock Azure usage dataset - had to identify churn patterns. Product case study was about improving Microsoft Teams adoption. Final round with hiring manager next week. Microsoft offers great stability and learning opportunities.

STATUS HISTORY:
- Added to wishlist: 35 days ago
- Applied on LinkedIn: 30 days ago
- Initial recruiter screen with Rajesh: 25 days ago
- Moved to interview stage: 25 days ago
- Round 1 (Data Analysis): 18 days ago
- Round 2 (Product Case): 10 days ago
- Final round scheduled: 3 days ago

INTERVIEW NOTES:
Round 1 (Data Analysis):
- Given Azure usage dataset (100K rows)
- Task: Identify churn patterns and propose interventions
- Used Python for analysis, Tableau for visualization
- Feedback: Strong analytical approach

Round 2 (Product Case Study):
- Case: Improve Microsoft Teams adoption in enterprises
- Presented user research, competitive analysis, and roadmap
- Q&A focused on metrics and prioritization
- Feedback: Good structure, need more depth on execution

Round 3 (Hiring Manager):
- Scheduled for next week
- Will discuss career goals and team fit

FOLLOW UPS:
- Rajesh shared positive feedback from first two rounds
- Prepared questions for hiring manager about team structure""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=30),
                "created_at": now - timedelta(days=35),
                "tags": ["big-tech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 35},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 30},
                    {"type": "UPDATED", "desc": "Initial recruiter screen with Rajesh", "days_offset": 25},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Round 1: Data analysis completed", "days_offset": 18},
                    {"type": "UPDATED", "desc": "Round 2: Product case study completed", "days_offset": 10},
                    {"type": "UPDATED", "desc": "Final round with hiring manager scheduled", "days_offset": 3}
                ]
            },
            {
                "company": "DoorDash",
                "title": "Product Intern",
                "status": "INTERVIEW",
                "priority": "MEDIUM",
                "source": "WELLFOUND",
                "url": "https://doordash.com/careers/product-intern",
                "salary_range": "20-25 LPA",
                "notes": """LOCATION: Bangalore, India (Remote Onsite)

RECRUITER: Michael Torres (michael@doordash.com)

JOB DESCRIPTION:
DoorDash offers a product internship focusing on their food delivery and logistics platform. You'll work on consumer experience, dasher (driver) experience, or merchant tools. Fast-paced environment with real impact.

REQUIREMENTS:
- Currently pursuing or recently graduated
- Interest in logistics/marketplace products
- Strong analytical skills
- Good communication abilities

PERSONAL NOTES:
Virtual onsite scheduled for next week. 3 back-to-back interviews: product sense (45 min), analytical case study (45 min), and behavioral (30 min). Excited but nervous! DoorDash is a leader in food delivery and their marketplace dynamics are fascinating. The internship could lead to full-time.

STATUS HISTORY:
- Added to wishlist: 25 days ago
- Applied on Wellfound: 22 days ago
- Recruiter screen completed: 18 days ago
- Moved to interview stage: 18 days ago
- Virtual onsite scheduled: 5 days ago

INTERVIEW NOTES:
Screening Call:
- Discussed interest in marketplace products
- Talked about previous internship experience
- Michael explained the internship structure
- Moved to onsite quickly

Virtual Onsite (Scheduled):
- Round 1: Product Sense - Design a feature for dashers
- Round 2: Analytical - Optimize delivery time metrics
- Round 3: Behavioral - Team fit and culture

Preparation:
- Studied DoorDash's product and metrics
- Practiced marketplace design questions
- Prepared STAR stories for behavioral

FOLLOW UPS:
- Michael sent detailed interview schedule
- Connected with former DoorDash intern for tips""",
                "resume_id": resumes["resume_4"].id,
                "applied_at": now - timedelta(days=22),
                "created_at": now - timedelta(days=25),
                "tags": ["food-tech", "internship"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 25},
                    {"type": "STATUS_CHANGED", "desc": "Applied on Wellfound", "days_offset": 22},
                    {"type": "UPDATED", "desc": "Recruiter screen completed", "days_offset": 18},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 18},
                    {"type": "UPDATED", "desc": "Virtual onsite scheduled", "days_offset": 5}
                ]
            },
            
            # OFFER (2 applications)
            {
                "company": "Google",
                "title": "Associate Product Manager",
                "status": "OFFER",
                "priority": "HIGH",
                "source": "REFERRAL",
                "url": "https://google.com/careers/apm",
                "salary_range": "40-50 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Emily Zhang (emily@google.com)

JOB DESCRIPTION:
Google's APM program is legendary - it's where many top product leaders started. You'll work on Search, Cloud, Android, or AI products. The program includes mentorship, rotations, and incredible growth opportunities.

REQUIREMENTS:
- 0-2 years of product experience
- Strong technical background
- Excellent problem-solving skills
- Leadership potential

PERSONAL NOTES:
Received offer! This is a dream come true. 42 LPA base + 10 LPA bonus + RSUs worth 15 LPA over 4 years. Total comp ~57 LPA. Need to decide by end of month. The interview process was intense but fair - 5 rounds including executive interview. Emily was amazing throughout the process.

OFFER DETAILS:
- Base Salary: 42 LPA
- Sign-on Bonus: 10 LPA
- RSUs: $100K over 4 years (~15 LPA)
- Total First Year: ~57 LPA
- Joining Date: Flexible within 2 months

STATUS HISTORY:
- Added to wishlist: 50 days ago
- Applied through referral: 45 days ago
- Initial screen with Emily: 40 days ago
- Moved to interview stage: 40 days ago
- Round 1 (Product Sense): 35 days ago
- Round 2 (Technical): 30 days ago
- Round 3 (Behavioral): 25 days ago
- Round 4 (Executive): 18 days ago
- Moved to HR round: 15 days ago
- HR round completed: 10 days ago
- OFFER RECEIVED: 5 days ago

INTERVIEW NOTES:
Round 1 (Product Sense):
- Case study: Improve Google Photos sharing
- Discussed user journey and metrics
- Feedback: Strong product thinking

Round 2 (Technical):
- System design for a new Google feature
- Technical depth questions
- Feedback: Good technical foundation

Round 3 (Behavioral):
- Leadership examples
- Conflict resolution
- Feedback: Strong cultural fit

Round 4 (Executive):
- Interview with Director of Product
- Strategic thinking questions
- Feedback: Impressed with vision

FOLLOW UPS:
- Emily sent offer letter yesterday
- Asked for time to consider until month-end
- Emily was very understanding""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=45),
                "created_at": now - timedelta(days=50),
                "tags": ["big-tech", "dream-company", "offer", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 50},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 45},
                    {"type": "UPDATED", "desc": "Initial screen with Emily Zhang", "days_offset": 40},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 40},
                    {"type": "UPDATED", "desc": "Round 1: Product sense completed", "days_offset": 35},
                    {"type": "UPDATED", "desc": "Round 2: Technical completed", "days_offset": 30},
                    {"type": "UPDATED", "desc": "Round 3: Behavioral completed", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Round 4: Executive interview completed", "days_offset": 18},
                    {"type": "STATUS_CHANGED", "desc": "Moved to HR round", "days_offset": 15},
                    {"type": "UPDATED", "desc": "HR round completed - salary discussion", "days_offset": 10},
                    {"type": "STATUS_CHANGED", "desc": "OFFER RECEIVED! 42 LPA + 10 LPA bonus + RSUs", "days_offset": 5}
                ]
            },
            {
                "company": "Atlassian",
                "title": "Product Analyst",
                "status": "OFFER",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://atlassian.com/careers/product-analyst",
                "salary_range": "28-35 LPA",
                "notes": """LOCATION: Bangalore, India (Remote Option)

RECRUITER: Mark Wilson (mark@atlassian.com)

JOB DESCRIPTION:
Atlassian is hiring a Product Analyst for their team collaboration tools (Jira, Confluence, Trello). You'll work on product analytics, user behavior analysis, and data-driven product decisions for their suite of developer tools.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and data visualization skills
- Experience with developer tools preferred
- Excellent communication skills

PERSONAL NOTES:
Offer received! 32 LPA total compensation (28 LPA base + 4 LPA bonus). Great work culture and remote-friendly - can work from anywhere in India. Comparing with Google offer. Atlassian has amazing company values (Open, Company-Built, No Bullshit) and their products are used by millions of developers globally.

OFFER DETAILS:
- Base Salary: 28 LPA
- Performance Bonus: 4 LPA
- RSUs: $30K over 3 years
- Total First Year: ~32 LPA
- Remote Work: Fully remote option
- Joining Date: Flexible within 6 weeks

STATUS HISTORY:
- Added to wishlist: 42 days ago
- Applied on LinkedIn: 38 days ago
- Recruiter screen with Mark: 32 days ago
- Moved to interview stage: 32 days ago
- Round 1 (Data Analysis): 28 days ago
- Round 2 (Product Case): 22 days ago
- Round 3 (Cross-functional): 16 days ago
- Moved to HR round: 12 days ago
- HR round completed: 8 days ago
- OFFER RECEIVED: 4 days ago

INTERVIEW NOTES:
Round 1 (Data Analysis):
- Given Jira usage dataset
- Task: Identify patterns and suggest improvements
- Used SQL and Python for analysis
- Feedback: Strong analytical skills

Round 2 (Product Case):
- Case: Improve Confluence adoption
- Presented user research and roadmap
- Q&A on metrics and prioritization
- Feedback: Good product sense

Round 3 (Cross-functional):
- Panel interview with PM, Eng, Design
- Scenario-based questions
- Feedback: Great team collaboration skills

HR Round:
- Discussed compensation and benefits
- Mark explained Atlassian culture deeply
- Remote work policy explained

FOLLOW UPS:
- Mark sent offer letter
- Asked for 1 week to consider
- Mark was very supportive""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=38),
                "created_at": now - timedelta(days=42),
                "tags": ["s", "offer", "remote"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 42},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 38},
                    {"type": "UPDATED", "desc": "Recruiter screen with Mark Wilson", "days_offset": 32},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 32},
                    {"type": "UPDATED", "desc": "Round 1: Data analysis completed", "days_offset": 28},
                    {"type": "UPDATED", "desc": "Round 2: Product case completed", "days_offset": 22},
                    {"type": "UPDATED", "desc": "Round 3: Cross-functional completed", "days_offset": 16},
                    {"type": "STATUS_CHANGED", "desc": "Moved to HR round", "days_offset": 12},
                    {"type": "UPDATED", "desc": "HR round completed", "days_offset": 8},
                    {"type": "STATUS_CHANGED", "desc": "OFFER RECEIVED! 32 LPA total comp", "days_offset": 4}
                ]
            },
            
            # REJECTED (5 applications)
            {
                "company": "Uber",
                "title": "Associate Product Manager",
                "status": "REJECTED",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://uber.com/careers/apm",
                "salary_range": "35-45 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Alex Turner (alex@uber.com)

JOB DESCRIPTION:
Uber's APM program focuses on their mobility and delivery platforms. You'll work on rider experience, driver experience, or Uber Eats. The role involves deep marketplace thinking and operational excellence.

REQUIREMENTS:
- 0-2 years of product experience
- Strong analytical skills
- Understanding of marketplace dynamics
- Data-driven decision making

PERSONAL NOTES:
Rejected after 3 interview rounds. Feedback was constructive - strong product sense but needed more experience with marketplace dynamics (supply-demand balancing, network effects). Alex was very professional and encouraged me to apply again in 6 months after gaining more marketplace experience. Uber is intense but the learning would have been incredible.

REJECTION DETAILS:
- Rejected after 3 interview rounds
- Reason: Need more marketplace dynamics experience
- Feedback: Strong product sense and communication
- Recruiter encouraged re-application in 6 months

STATUS HISTORY:
- Added to wishlist: 65 days ago
- Applied on LinkedIn: 60 days ago
- Recruiter screen with Alex: 55 days ago
- Moved to interview stage: 55 days ago
- Round 1 (Product Sense): 50 days ago
- Round 2 (Marketplace Dynamics): 45 days ago
- Round 3 (Behavioral): 40 days ago
- REJECTED: 35 days ago

INTERVIEW NOTES:
Round 1 (Product Sense):
- Case study: Improve Uber pickup experience
- Discussed user journey and pain points
- Feedback: Strong product thinking

Round 2 (Marketplace Dynamics):
- Deep dive on supply-demand optimization
- Questions on pricing and incentives
- Struggled with network effects concepts
- Feedback: Need more marketplace experience

Round 3 (Behavioral):
- Leadership and conflict resolution
- Cultural fit assessment
- Feedback: Good cultural fit

FOLLOW UPS:
- Alex called to deliver rejection personally
- Provided detailed feedback
- Encouraged to re-apply in 6 months
- Connected on LinkedIn for future opportunities""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=60),
                "created_at": now - timedelta(days=65),
                "tags": ["big-tech", "rejected"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 65},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 60},
                    {"type": "UPDATED", "desc": "Recruiter screen with Alex Turner", "days_offset": 55},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 55},
                    {"type": "UPDATED", "desc": "Round 1: Product sense completed", "days_offset": 50},
                    {"type": "UPDATED", "desc": "Round 2: Marketplace dynamics completed", "days_offset": 45},
                    {"type": "UPDATED", "desc": "Round 3: Behavioral completed", "days_offset": 40},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Need more marketplace experience", "days_offset": 35}
                ]
            },
            {
                "company": "Meesho",
                "title": "Product Operations",
                "status": "REJECTED",
                "priority": "MEDIUM",
                "source": "INSTAHYRE",
                "url": "https://meesho.com/careers/product-ops",
                "salary_range": "18-25 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Priya Sharma (priya@meesho.com)

JOB DESCRIPTION:
Meesho is hiring a Product Operations specialist for their social commerce platform. You'll work on seller onboarding, order management, and cross-functional coordination. Role requires deep understanding of e-commerce operations.

REQUIREMENTS:
- 1-2 years of e-commerce operations experience
- Strong organizational skills
- Experience with seller platforms
- Good communication abilities

PERSONAL NOTES:
Rejected after screening call. Priya was looking for someone with more specific e-commerce experience - particularly with seller onboarding and supply chain operations. My background was more in product analytics. Good learning experience - now I know what specific skills to build for e-commerce ops roles.

REJECTION DETAILS:
- Rejected after screening call
- Reason: Need more e-commerce specific experience
- Feedback: Good product knowledge but not the right fit for ops
- Recruiter suggested applying for analytics roles instead

STATUS HISTORY:
- Added to wishlist: 43 days ago
- Applied on Instahyre: 40 days ago
- Screening call completed: 38 days ago
- REJECTED: 37 days ago

INTERVIEW NOTES:
Screening Call:
- Discussed my product analytics background
- Priya explained the role's focus on seller operations
- Asked about e-commerce experience
- I had limited direct e-commerce ops experience
- Feedback: Good fit for analytics, not ops

FOLLOW UPS:
- Priya suggested applying for analytics roles
- Connected with Meesho analytics team on LinkedIn
- Will apply for analytics role in future""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=40),
                "created_at": now - timedelta(days=43),
                "tags": ["e-commerce", "rejected"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 43},
                    {"type": "STATUS_CHANGED", "desc": "Applied on Instahyre", "days_offset": 40},
                    {"type": "UPDATED", "desc": "Screening call completed", "days_offset": 38},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Need more e-commerce experience", "days_offset": 37}
                ]
            },
            {
                "company": "Airbnb",
                "title": "Product Intern",
                "status": "REJECTED",
                "priority": "HIGH",
                "source": "COMPANY_WEBSITE",
                "url": "https://airbnb.com/careers/product-intern",
                "salary_range": "25-30 LPA",
                "notes": """LOCATION: Bangalore, India (Remote)

RECRUITER: Jessica Lee (jessica@airbnb.com)

JOB DESCRIPTION:
Airbnb's product internship focuses on their hosting and guest experience platforms. You'll work on features that connect millions of hosts and guests globally. The role involves user research, feature definition, and cross-functional collaboration.

REQUIREMENTS:
- Currently pursuing or recently graduated
- Interest in travel/hospitality
- Strong analytical skills
- Excellent communication abilities

PERSONAL NOTES:
Rejected after take-home assignment. My solution was technically sound but they went with a candidate who had more travel industry experience. The assignment was to design a feature for improving host onboarding - I focused too much on the technical aspects and not enough on the hospitality domain knowledge. Tough competition but great learning!

REJECTION DETAILS:
- Rejected after take-home assignment
- Reason: Went with candidate having travel industry experience
- Feedback: Strong technical approach, need more domain knowledge
- Recruiter encouraged to apply again after gaining travel industry exposure

STATUS HISTORY:
- Added to wishlist: 58 days ago
- Applied on company website: 55 days ago
- Take-home assignment received: 50 days ago
- Submitted assignment: 47 days ago
- REJECTED: 42 days ago

INTERVIEW NOTES:
Take-home Assignment:
- Task: Design a feature to improve host onboarding
- Created user journey maps and wireframes
- Proposed verification and trust-building features
- Focused on technical implementation
- Feedback: Strong execution but lacked travel domain insights

FOLLOW UPS:
- Jessica provided detailed feedback
- Suggested gaining travel industry experience
- Connected with Airbnb hosts on LinkedIn to understand domain
- Will apply again after building domain knowledge""",
                "resume_id": resumes["resume_4"].id,
                "applied_at": now - timedelta(days=55),
                "created_at": now - timedelta(days=58),
                "tags": ["travel-tech", "internship", "rejected"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 58},
                    {"type": "STATUS_CHANGED", "desc": "Applied on company website", "days_offset": 55},
                    {"type": "UPDATED", "desc": "Take-home assignment received", "days_offset": 50},
                    {"type": "UPDATED", "desc": "Submitted take-home assignment", "days_offset": 47},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Went with candidate having travel industry experience", "days_offset": 42}
                ]
            },
            {
                "company": "Flipkart",
                "title": "Business Analyst",
                "status": "REJECTED",
                "priority": "MEDIUM",
                "source": "LINKEDIN",
                "url": "https://flipkart.com/careers/business-analyst",
                "salary_range": "16-22 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Srinivas Rao (srinivas@flipkart.com)

JOB DESCRIPTION:
Flipkart is hiring a Business Analyst for their e-commerce platform. You'll analyze customer behavior, optimize conversion funnels, and provide insights for product and business decisions. Heavy focus on SQL and data visualization.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong SQL skills (complex queries, joins, window functions)
- Experience with data visualization tools
- Understanding of e-commerce metrics

PERSONAL NOTES:
Rejected after technical assessment. The SQL questions were much tougher than expected - complex joins, window functions, and performance optimization. Data visualization questions required deep knowledge of Tableau/Power BI. Need to practice more advanced SQL and learn visualization tools better. Flipkart's assessment is known to be rigorous.

REJECTION DETAILS:
- Rejected after technical assessment
- Reason: Technical assessment score below threshold
- Feedback: Good analytical thinking, need stronger SQL skills
- Recruiter suggested re-applying after 3 months

STATUS HISTORY:
- Added to wishlist: 30 days ago
- Applied on LinkedIn: 28 days ago
- Technical assessment received: 25 days ago
- Completed assessment: 24 days ago
- REJECTED: 22 days ago

INTERVIEW NOTES:
Technical Assessment:
- Section 1: SQL (10 questions, 45 mins)
  - Complex joins and subqueries
  - Window functions and CTEs
  - Query optimization
  - Scored 6/10
  
- Section 2: Data Visualization (5 questions, 30 mins)
  - Tableau/Power BI scenarios
  - Dashboard design principles
  - Metric definitions
  - Scored 3/5
  
- Section 3: Case Study (1 question, 45 mins)
  - Analyze Flipkart's cart abandonment
  - Provide recommendations
  - Scored 7/10

Total: 16/20 (Threshold was 17/20)

FOLLOW UPS:
- Srinivas provided detailed score breakdown
- Recommended SQL practice resources
- Will re-apply after 3 months of preparation""",
                "resume_id": resumes["resume_3"].id,
                "applied_at": now - timedelta(days=28),
                "created_at": now - timedelta(days=30),
                "tags": ["e-commerce", "analytics", "rejected"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 30},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 28},
                    {"type": "UPDATED", "desc": "Technical assessment received", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Completed technical assessment", "days_offset": 24},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Technical assessment score below threshold", "days_offset": 22}
                ]
            },
            {
                "company": "Amazon",
                "title": "Product Associate",
                "status": "REJECTED",
                "priority": "HIGH",
                "source": "REFERRAL",
                "url": "https://amazon.com/careers/product-associate",
                "salary_range": "28-35 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: David Miller (david@amazon.com)

JOB DESCRIPTION:
Amazon is hiring a Product Associate for their consumer business. You'll work on customer-obsessed product development following Amazon's leadership principles. The role involves deep customer research, data analysis, and working with engineering teams.

REQUIREMENTS:
- 0-2 years of product experience
- Strong customer obsession
- Data-driven decision making
- Alignment with Amazon's leadership principles

PERSONAL NOTES:
Rejected after 2 rounds. The issue was alignment with Amazon's leadership principles - particularly "Customer Obsession" and "Bias for Action". My answers were too theoretical and didn't demonstrate enough real-world application of these principles. Great learning experience - Amazon's interview process really tests cultural fit. Will apply again after gaining more experience and better understanding of the principles.

REJECTION DETAILS:
- Rejected after 2 interview rounds
- Reason: Leadership principles alignment issue
- Feedback: Good product skills, need more practical LP examples
- Recruiter suggested re-applying after 6 months

STATUS HISTORY:
- Added to wishlist: 80 days ago
- Applied through referral: 75 days ago
- Initial screen completed: 70 days ago
- Moved to interview stage: 70 days ago
- Round 1 (Leadership Principles): 65 days ago
- Round 2 (Product Case): 60 days ago
- REJECTED: 55 days ago

INTERVIEW NOTES:
Round 1 (Leadership Principles):
- Behavioral questions on each LP
- STAR format responses required
- Struggled with "Bias for Action" examples
- Feedback: Too theoretical, need concrete examples

Round 2 (Product Case):
- Case: Improve Amazon's delivery experience
- Focused on customer research and metrics
- Good analytical approach
- Feedback: Strong analysis, but missed customer obsession

Amazon Leadership Principles:
- Customer Obsession - Need more examples
- Ownership - Good examples
- Invent and Simplify - Good examples
- Are Right, A Lot - Need more examples
- Learn and Be Curious - Good examples
- Bias for Action - Struggled here
- Frugality - Good examples

FOLLOW UPS:
- David provided detailed LP feedback
- Recommended reading "Working Backwards"
- Will prepare better LP examples for next time""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=75),
                "created_at": now - timedelta(days=80),
                "tags": ["big-tech", "rejected", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 80},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 75},
                    {"type": "UPDATED", "desc": "Initial screen completed", "days_offset": 70},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 70},
                    {"type": "UPDATED", "desc": "Round 1: Leadership principles completed", "days_offset": 65},
                    {"type": "UPDATED", "desc": "Round 2: Product case completed", "days_offset": 60},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Leadership principles alignment issue", "days_offset": 55}
                ]
            }
        ]
        
        for app_data in applications_data:
            activities = app_data.pop("activities")
            tags = app_data.pop("tags", [])
            
            application = Application(
                user_id=user.id,
                **app_data
            )
            db.add(application)
            db.flush()
            
            # Add tags
            for tag in tags:
                app_tag = ApplicationTag(application_id=application.id, tag=tag)
                db.add(app_tag)
            
            # Add activity logs
            for activity in activities:
                activity_log = ActivityLog(
                    user_id=user.id,
                    application_id=application.id,
                    activity_type=activity["type"],
                    description=activity["desc"],
                    created_at=now - timedelta(days=activity["days_offset"])
                )
                db.add(activity_log)
        
        db.commit()
        print("✅ Database seeded successfully!")
        print(f"Created user: {user.email}")
        print(f"Created {len(resumes)} resumes")
        print(f"Created {len(applications_data)} applications")
        
        # Print summary
        status_counts = {}
        for app in applications_data:
            status = app["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print("\nApplication distribution:")
        for status, count in sorted(status_counts.items()):
            print(f"  {status}: {count}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
