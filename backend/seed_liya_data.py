"""
Seed script to populate the database with demo data for Liya.
Creates user liya@gmail.com with applications and work experience context.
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


def seed_liya_database():
    """Populate the database with demo data for Liya."""
    print("Starting Liya database seed...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    try:
        # Check if user already exists and delete to re-seed
        existing_user = db.query(User).filter(User.email == "liya@gmail.com").first()
        if existing_user:
            print("User liya@gmail.com already exists. Deleting and re-seeding...")
            db.delete(existing_user)
            db.commit()
        
        # Create user
        print("Creating user...")
        user = User(
            email="liya@gmail.com",
            password_hash=hash_password("liya1234"),
            full_name="Liya Patel"
        )
        db.add(user)
        db.flush()
        
        # Create resumes
        print("Creating resumes...")
        resumes = {}
        resume_data = [
            {
                "filename": "Liya_PM_Resume_v1.pdf",
                "file_path": "/uploads/resumes/liya_pm_resume_v1.pdf",
                "size_bytes": 235000,
                "mime_type": "application/pdf"
            },
            {
                "filename": "Liya_Data_Resume.pdf",
                "file_path": "/uploads/resumes/liya_data_resume.pdf",
                "size_bytes": 248000,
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
            # WISHLIST (1 application)
            {
                "company": "Zerodha",
                "title": "Product Analyst",
                "status": "WISHLIST",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://zerodha.com/careers/product-analyst",
                "salary_range": "20-30 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Not yet contacted

JOB DESCRIPTION:
Zerodha is hiring a Product Analyst for their trading and investment platform. You'll analyze user behavior, optimize trading flows, and work on product metrics for India's largest discount broker.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong SQL and data visualization skills
- Understanding of financial markets preferred
- Excellent analytical thinking

PERSONAL NOTES:
Interesting fintech company in the trading space. Their product is clean and user-friendly. Would be great to work on financial products. Need to research more about their tech stack and product culture.

WORK EXPERIENCE CONTEXT:
My 2 years of experience in data analytics at a fintech startup aligns well with this role. I've worked on user behavior analysis and product metrics.

STATUS HISTORY:
- Added to wishlist: Today

FOLLOW UPS:
None yet""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": None,
                "created_at": now - timedelta(days=1),
                "tags": ["fintech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 1}
                ]
            },
            
            # APPLIED (3 applications)
            {
                "company": "Razorpay",
                "title": "Product Analyst",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://razorpay.com/careers/product-analyst",
                "salary_range": "22-30 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Ankit Sharma (ankit.sharma@razorpay.com)

JOB DESCRIPTION:
Razorpay is seeking a Product Analyst to join their analytics team. You'll work on product metrics, user behavior analysis, and provide data-driven insights to shape product decisions.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong SQL and data visualization skills
- Experience with product analytics tools
- Understanding of fintech domain

PERSONAL NOTES:
Applied through LinkedIn. Strong match for my 2 years of fintech analytics experience. My background in payment gateway analytics at my previous company is directly relevant. Followed up with HR on email.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Analyzed payment transaction data
- Built dashboards for product metrics
- Worked with SQL, Python, Tableau
- Collaborated with product team on feature optimization

STATUS HISTORY:
- Added to wishlist: 10 days ago
- Applied on LinkedIn: 8 days ago
- Follow-up email sent: 3 days ago

FOLLOW UPS:
- Sent follow-up email to Ankit Sharma
- Connected with current Razorpay employee on LinkedIn""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=8),
                "created_at": now - timedelta(days=10),
                "tags": ["fintech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 10},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 8},
                    {"type": "UPDATED", "desc": "Followed up with HR", "days_offset": 3}
                ]
            },
            {
                "company": "CRED",
                "title": "Business Analyst",
                "status": "APPLIED",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://cred.careers/business-analyst",
                "salary_range": "24-32 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Sneha Reddy (sneha@cred.club)

JOB DESCRIPTION:
CRED is hiring a Business Analyst for their premium fintech platform. You'll analyze user behavior, identify growth opportunities, and work on product analytics.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and Python skills
- Experience with A/B testing
- Understanding of credit/fintech domain

PERSONAL NOTES:
Premium fintech with excellent product culture. My experience in credit card analytics at PayTech is directly relevant. Strong focus on data-driven decision making aligns with my background.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Analyzed credit card transaction patterns
- Built fraud detection models
- Created user segmentation analysis
- Presented insights to product leadership

STATUS HISTORY:
- Added to wishlist: 5 days ago
- Applied on LinkedIn: 4 days ago

FOLLOW UPS:
- Connected with CRED data team on LinkedIn
- Waiting for recruiter response""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=4),
                "created_at": now - timedelta(days=5),
                "tags": ["fintech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 5},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 4}
                ]
            },
            {
                "company": "PhonePe",
                "title": "Product Associate",
                "status": "APPLIED",
                "priority": "MEDIUM",
                "source": "COMPANY_WEBSITE",
                "url": "https://phonepe.com/careers/product-associate",
                "salary_range": "18-25 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Karthik Rajan (karthik@phonepe.com)

JOB DESCRIPTION:
PhonePe is seeking a Product Associate for their UPI payments and financial services products. You'll work on feature definition, user research, and product execution.

REQUIREMENTS:
- 0-2 years of product experience
- Understanding of payments domain
- Strong analytical skills
- Good communication abilities

PERSONAL NOTES:
Applied directly on careers page. UPI payments space is huge. My fintech analytics experience gives me good domain knowledge. Good for transitioning from analytics to product.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Worked closely with product team
- Gained understanding of payments domain
- Built user journey analysis
- Participated in product planning meetings

STATUS HISTORY:
- Added to wishlist: 3 days ago
- Applied on company website: 2 days ago

FOLLOW UPS:
- Application submitted successfully
- Awaiting acknowledgment email""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=2),
                "created_at": now - timedelta(days=3),
                "tags": ["fintech", "payments"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 3},
                    {"type": "STATUS_CHANGED", "desc": "Applied on company website", "days_offset": 2}
                ]
            },
            
            # ASSESSMENT (2 applications)
            {
                "company": "Juspay",
                "title": "Product Analyst",
                "status": "ASSESSMENT",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://juspay.com/careers/product-analyst",
                "salary_range": "22-30 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Arvind Krishnan (arvind@juspay.com)

JOB DESCRIPTION:
Juspay is hiring a Product Analyst for their UPI and payments platform. You'll analyze payment flows, identify optimization opportunities, and work on product metrics.

REQUIREMENTS:
- 1-2 years of product/analytics experience
- Strong SQL and data analysis skills
- Understanding of UPI/payments infrastructure
- Problem-solving mindset

PERSONAL NOTES:
Completed case study assessment on payment flow optimization. The case study was challenging - had to analyze transaction failure patterns. My fintech analytics experience helped. Awaiting results.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Analyzed payment failure patterns
- Built transaction monitoring dashboards
- Worked on payment gateway optimization
- Deep understanding of UPI flows

STATUS HISTORY:
- Added to wishlist: 15 days ago
- Applied on LinkedIn: 13 days ago
- Assessment link received: 10 days ago
- Completed case study: 8 days ago
- Moved to assessment stage: 8 days ago

INTERVIEW NOTES:
Case study focused on:
- Analyzing 500K+ transaction records
- Identifying failure patterns by payment method
- Proposing UX improvements
- Estimating impact of proposed changes

FOLLOW UPS:
- Submitted case study on time
- Followed up with Arvind for timeline""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=13),
                "created_at": now - timedelta(days=15),
                "tags": ["fintech", "analytics", "assessment"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 15},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 13},
                    {"type": "UPDATED", "desc": "Assessment link received", "days_offset": 10},
                    {"type": "UPDATED", "desc": "Completed case study assessment", "days_offset": 8},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 8}
                ]
            },
            {
                "company": "Groww",
                "title": "Product Operations",
                "status": "ASSESSMENT",
                "priority": "MEDIUM",
                "source": "WELLFOUND",
                "url": "https://wellfound.com/groww/product-ops",
                "salary_range": "18-25 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Vikram Singh (vikram@groww.in)

JOB DESCRIPTION:
Groww is looking for a Product Operations specialist to streamline product processes. You'll work on product launch coordination, user feedback management, and cross-functional team alignment.

REQUIREMENTS:
- 1-2 years of product/ops experience
- Strong organizational skills
- Experience with project management tools
- Excellent communication abilities

PERSONAL NOTES:
Screening call with recruiter went well. Vikram asked about my experience with cross-functional teams. Technical assessment pending - it's a case study on optimizing product launch processes.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Coordinated with product, engineering, and design teams
- Managed product launch analytics
- Created cross-functional dashboards
- Led weekly product review meetings

STATUS HISTORY:
- Added to wishlist: 12 days ago
- Applied on Wellfound: 10 days ago
- Screening call completed: 6 days ago
- Moved to assessment stage: 6 days ago

INTERVIEW NOTES:
Screening call discussion:
- Experience with product launches
- Cross-functional collaboration examples
- Tools used for project management
- Interest in SaaS domain

FOLLOW UPS:
- Screening call went positively
- Assessment case study received yesterday""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=10),
                "created_at": now - timedelta(days=12),
                "tags": ["fintech", "operations"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 12},
                    {"type": "STATUS_CHANGED", "desc": "Applied on Wellfound", "days_offset": 10},
                    {"type": "UPDATED", "desc": "Screening call with recruiter completed", "days_offset": 6},
                    {"type": "STATUS_CHANGED", "desc": "Moved to assessment stage", "days_offset": 6}
                ]
            },
            
            # INTERVIEW (2 applications)
            {
                "company": "Stripe",
                "title": "Product Analyst",
                "status": "INTERVIEW",
                "priority": "HIGH",
                "source": "REFERRAL",
                "url": "https://stripe.com/careers/product-analyst",
                "salary_range": "35-45 LPA",
                "notes": """LOCATION: Remote (US hours)

RECRUITER: Sarah Chen (sarah@stripe.com)

JOB DESCRIPTION:
Stripe is hiring a Product Analyst for their payments infrastructure. You'll work on product metrics, user analytics, and data-driven product decisions for their global payments platform.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and data visualization skills
- Experience with payments/fintech preferred
- Excellent analytical thinking

PERSONAL NOTES:
Dream company! First round with product manager went well - we discussed payment analytics and metrics. Technical interview scheduled for next week. My fintech analytics experience is a strong match.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Built payment analytics from scratch
- Created real-time monitoring dashboards
- Analyzed 10M+ transactions monthly
- Presented insights to C-level executives

STATUS HISTORY:
- Added to wishlist: 25 days ago
- Applied through referral: 22 days ago
- Recruiter screening with Sarah: 18 days ago
- First product interview: 12 days ago
- Moved to interview stage: 12 days ago
- Technical interview scheduled: 5 days ago

INTERVIEW NOTES:
Round 1 (Product Analytics):
- Discussed payment metrics and KPIs
- Case study on improving Stripe dashboard
- Asked about analytics best practices
- Feedback: Strong analytical background

Round 2 (Technical):
- Scheduled for next Tuesday
- Will focus on SQL and data modeling
- Need to prepare for technical depth

FOLLOW UPS:
- Sarah provided positive feedback from Round 1
- Connected with current Stripe analyst on LinkedIn for insights""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=22),
                "created_at": now - timedelta(days=25),
                "tags": ["fintech", "dream-company", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 25},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 22},
                    {"type": "UPDATED", "desc": "Recruiter screening call with Sarah Chen", "days_offset": 18},
                    {"type": "UPDATED", "desc": "First product interview completed", "days_offset": 12},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 12},
                    {"type": "UPDATED", "desc": "Technical interview scheduled", "days_offset": 5}
                ]
            },
            {
                "company": "Microsoft",
                "title": "Business Analyst",
                "status": "INTERVIEW",
                "priority": "HIGH",
                "source": "LINKEDIN",
                "url": "https://microsoft.com/careers/business-analyst",
                "salary_range": "30-40 LPA",
                "notes": """LOCATION: Bangalore, India

RECRUITER: Rajesh Kumar (rajesh@microsoft.com)

JOB DESCRIPTION:
Microsoft is hiring a Business Analyst for their cloud and AI products. You'll analyze product usage data, identify improvement areas, and work with product teams on feature prioritization.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and data visualization skills
- Experience with cloud products preferred
- Excellent analytical thinking

PERSONAL NOTES:
Completed 2 rounds so far. Data analysis round involved working with Azure usage dataset. Product case study was about improving Microsoft 365 adoption. Final round with hiring manager next week.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Built analytics dashboards from scratch
- Experience with cloud-based data tools
- Strong SQL and Python skills
- Presented data-driven recommendations

STATUS HISTORY:
- Added to wishlist: 30 days ago
- Applied on LinkedIn: 25 days ago
- Initial recruiter screen with Rajesh: 20 days ago
- Moved to interview stage: 20 days ago
- Round 1 (Data Analysis): 15 days ago
- Round 2 (Product Case): 8 days ago
- Final round scheduled: 3 days ago

INTERVIEW NOTES:
Round 1 (Data Analysis):
- Given Azure usage dataset (100K rows)
- Task: Identify usage patterns and propose improvements
- Used Python for analysis, Power BI for visualization
- Feedback: Strong analytical approach

Round 2 (Product Case Study):
- Case: Improve Microsoft 365 adoption in enterprises
- Presented user research, competitive analysis, and roadmap
- Q&A focused on metrics and prioritization
- Feedback: Good structure, strong data skills

Round 3 (Hiring Manager):
- Scheduled for next week
- Will discuss career goals and team fit

FOLLOW UPS:
- Rajesh shared positive feedback from first two rounds
- Prepared questions for hiring manager about team structure""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=25),
                "created_at": now - timedelta(days=30),
                "tags": ["big-tech", "analytics"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 30},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Initial recruiter screen with Rajesh", "days_offset": 20},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 20},
                    {"type": "UPDATED", "desc": "Round 1: Data analysis completed", "days_offset": 15},
                    {"type": "UPDATED", "desc": "Round 2: Product case study completed", "days_offset": 8},
                    {"type": "UPDATED", "desc": "Final round with hiring manager scheduled", "days_offset": 3}
                ]
            },
            
            # OFFER (1 application)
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
Atlassian is hiring a Product Analyst for their team collaboration tools (Jira, Confluence, Trello). You'll work on product analytics, user behavior analysis, and data-driven product decisions.

REQUIREMENTS:
- 1-3 years of analytics experience
- Strong SQL and data visualization skills
- Experience with developer tools preferred
- Excellent communication skills

PERSONAL NOTES:
Offer received! 30 LPA total compensation (26 LPA base + 4 LPA bonus). Great work culture and remote-friendly. My analytics experience and fintech background were strong matches. Comparing with other offers.

OFFER DETAILS:
- Base Salary: 26 LPA
- Performance Bonus: 4 LPA
- RSUs: $25K over 3 years
- Total First Year: ~30 LPA
- Remote Work: Fully remote option
- Joining Date: Flexible within 6 weeks

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Built analytics infrastructure from scratch
- Worked with cross-functional teams
- Strong SQL and data visualization skills
- Experience with SaaS metrics

STATUS HISTORY:
- Added to wishlist: 35 days ago
- Applied on LinkedIn: 30 days ago
- Recruiter screen with Mark: 25 days ago
- Moved to interview stage: 25 days ago
- Round 1 (Data Analysis): 20 days ago
- Round 2 (Product Case): 15 days ago
- Round 3 (Cross-functional): 10 days ago
- Moved to HR round: 8 days ago
- HR round completed: 5 days ago
- OFFER RECEIVED: 2 days ago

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
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=30),
                "created_at": now - timedelta(days=35),
                "tags": ["s", "offer", "remote"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 35},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 30},
                    {"type": "UPDATED", "desc": "Recruiter screen with Mark Wilson", "days_offset": 25},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 25},
                    {"type": "UPDATED", "desc": "Round 1: Data analysis completed", "days_offset": 20},
                    {"type": "UPDATED", "desc": "Round 2: Product case completed", "days_offset": 15},
                    {"type": "UPDATED", "desc": "Round 3: Cross-functional completed", "days_offset": 10},
                    {"type": "STATUS_CHANGED", "desc": "Moved to HR round", "days_offset": 8},
                    {"type": "UPDATED", "desc": "HR round completed", "days_offset": 5},
                    {"type": "STATUS_CHANGED", "desc": "OFFER RECEIVED! 30 LPA total comp", "days_offset": 2}
                ]
            },
            
            # REJECTED (2 applications)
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
Flipkart is hiring a Business Analyst for their e-commerce platform. You'll analyze customer behavior, optimize conversion funnels, and provide insights for product and business decisions.

REQUIREMENTS:
- 1-2 years of analytics experience
- Strong SQL skills (complex queries, joins, window functions)
- Experience with data visualization tools
- Understanding of e-commerce metrics

PERSONAL NOTES:
Rejected after technical assessment. The SQL questions were tougher than expected. My fintech analytics experience didn't directly translate to e-commerce domain knowledge. Need to practice more advanced SQL.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Strong SQL skills but focused on fintech queries
- Experience with payment data, not e-commerce
- Need to learn e-commerce metrics and patterns

REJECTION DETAILS:
- Rejected after technical assessment
- Reason: Technical assessment score below threshold
- Feedback: Good analytical thinking, need stronger SQL skills
- Recruiter suggested re-applying after 3 months

STATUS HISTORY:
- Added to wishlist: 20 days ago
- Applied on LinkedIn: 18 days ago
- Technical assessment received: 15 days ago
- Completed assessment: 14 days ago
- REJECTED: 12 days ago

INTERVIEW NOTES:
Technical Assessment:
- Section 1: SQL (10 questions, 45 mins)
  - Complex joins and subqueries
  - Window functions and CTEs
  - Query optimization
  - Scored 5/10
  
- Section 2: Data Visualization (5 questions, 30 mins)
  - Tableau/Power BI scenarios
  - Dashboard design principles
  - Metric definitions
  - Scored 3/5
  
- Section 3: Case Study (1 question, 45 mins)
  - Analyze Flipkart's cart abandonment
  - Provide recommendations
  - Scored 6/10

Total: 14/20 (Threshold was 17/20)

FOLLOW UPS:
- Srinivas provided detailed score breakdown
- Recommended SQL practice resources
- Will re-apply after 3 months of preparation""",
                "resume_id": resumes["resume_2"].id,
                "applied_at": now - timedelta(days=18),
                "created_at": now - timedelta(days=20),
                "tags": ["e-commerce", "analytics", "rejected"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 20},
                    {"type": "STATUS_CHANGED", "desc": "Applied on LinkedIn", "days_offset": 18},
                    {"type": "UPDATED", "desc": "Technical assessment received", "days_offset": 15},
                    {"type": "UPDATED", "desc": "Completed technical assessment", "days_offset": 14},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Technical assessment score below threshold", "days_offset": 12}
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
Amazon is hiring a Product Associate for their consumer business. You'll work on customer-obsessed product development following Amazon's leadership principles.

REQUIREMENTS:
- 0-2 years of product experience
- Strong customer obsession
- Data-driven decision making
- Alignment with Amazon's leadership principles

PERSONAL NOTES:
Rejected after 2 rounds. The issue was alignment with Amazon's leadership principles. My analytics background didn't translate well to product thinking. Need to gain more product experience.

WORK EXPERIENCE CONTEXT:
Previous role: Data Analyst at PayTech Solutions (1.5 years)
- Strong analytical skills
- Worked with product teams but in analytics capacity
- Need more direct product ownership experience
- Leadership principles need practical examples

REJECTION DETAILS:
- Rejected after 2 interview rounds
- Reason: Leadership principles alignment issue
- Feedback: Good analytical skills, need more product experience
- Recruiter suggested re-applying after 6 months

STATUS HISTORY:
- Added to wishlist: 45 days ago
- Applied through referral: 40 days ago
- Initial screen completed: 35 days ago
- Moved to interview stage: 35 days ago
- Round 1 (Leadership Principles): 30 days ago
- Round 2 (Product Case): 25 days ago
- REJECTED: 20 days ago

INTERVIEW NOTES:
Round 1 (Leadership Principles):
- Behavioral questions on each LP
- STAR format responses required
- Struggled with product-specific examples
- Feedback: Too theoretical, need concrete examples

Round 2 (Product Case):
- Case: Improve Amazon's delivery experience
- Focused on data analysis (my strength)
- Missed customer obsession aspects
- Feedback: Strong analysis, but missed product thinking

Amazon Leadership Principles:
- Customer Obsession - Need more examples
- Ownership - Good examples
- Invent and Simplify - Struggled here
- Are Right, A Lot - Need more examples
- Learn and Be Curious - Good examples
- Bias for Action - Struggled here
- Frugality - Good examples

FOLLOW UPS:
- David provided detailed LP feedback
- Recommended reading "Working Backwards"
- Will prepare better LP examples for next time""",
                "resume_id": resumes["resume_1"].id,
                "applied_at": now - timedelta(days=40),
                "created_at": now - timedelta(days=45),
                "tags": ["big-tech", "rejected", "referral"],
                "activities": [
                    {"type": "CREATED", "desc": "Added to wishlist", "days_offset": 45},
                    {"type": "STATUS_CHANGED", "desc": "Applied through referral", "days_offset": 40},
                    {"type": "UPDATED", "desc": "Initial screen completed", "days_offset": 35},
                    {"type": "STATUS_CHANGED", "desc": "Moved to interview stage", "days_offset": 35},
                    {"type": "UPDATED", "desc": "Round 1: Leadership principles completed", "days_offset": 30},
                    {"type": "UPDATED", "desc": "Round 2: Product case completed", "days_offset": 25},
                    {"type": "STATUS_CHANGED", "desc": "REJECTED - Leadership principles alignment issue", "days_offset": 20}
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
        print("✅ Liya database seeded successfully!")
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
        print(f"❌ Error seeding Liya database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_liya_database()
