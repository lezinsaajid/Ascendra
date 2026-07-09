"""AI parsing service for resumes and job descriptions."""

from typing import Any
from app.ai.parsers.resume_parser import ResumeParser, ParsedResume
from app.ai.parsers.job_parser import JobDescriptionParser


class ParsingService:
    """Service for parsing documents using AI/heuristics."""

    def __init__(self):
        self.resume_parser = ResumeParser()
        self.job_parser = JobDescriptionParser()

    def parse_resume(self, file_path: str, content: bytes, mime_type: str) -> dict[str, Any]:
        """Parse a resume file and return structured data."""
        parsed = self.resume_parser.parse_file(file_path, content, mime_type)
        
        return {
            "full_name": parsed.full_name,
            "email": parsed.email,
            "phone": parsed.phone,
            "skills": parsed.skills,
            "experience_years": parsed.experience_years,
            "education": parsed.education,
            "raw_text_length": len(parsed.raw_text),
        }

    def parse_job_description(self, job_description: str) -> dict[str, Any]:
        """Parse a job description and return structured data."""
        return self.job_parser.parse(job_description)
