"""Job description parser for extracting structured data from job postings."""

import re
from typing import Any
from dataclasses import dataclass


@dataclass
class ParsedJobDescription:
    """Structured data extracted from a job description."""
    title: str | None = None
    company: str | None = None
    location: str | None = None
    required_skills: list[str] = None
    preferred_skills: list[str] = None
    experience_years: int | None = None
    education_level: str | None = None
    salary_range: str | None = None
    job_type: str | None = None  # Full-time, Part-time, Contract, etc.
    remote: bool = False
    raw_text: str = ""

    def __post_init__(self):
        if self.required_skills is None:
            self.required_skills = []
        if self.preferred_skills is None:
            self.preferred_skills = []


class JobDescriptionParser:
    """Parse job descriptions to extract structured information."""

    # Common technical skills
    TECHNICAL_SKILLS = [
        'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin', 'go', 'rust',
        'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'rails', 'express',
        'sql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch', 'cassandra',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible', 'chef',
        'git', 'jenkins', 'ci/cd', 'agile', 'scrum', 'jira', 'confluence',
        'machine learning', 'data science', 'deep learning', 'nlp', 'ai', 'computer vision',
        'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'spark', 'hadoop',
        'html', 'css', 'typescript', 'graphql', 'rest', 'api', 'microservices',
        'linux', 'unix', 'windows', 'macos', 'bash', 'shell scripting',
        'testing', 'tdd', 'bdd', 'junit', 'pytest', 'selenium', 'cypress',
    ]

    # Soft skills
    SOFT_SKILLS = [
        'communication', 'leadership', 'teamwork', 'problem solving', 'analytical',
        'time management', 'organization', 'adaptability', 'creativity', 'critical thinking',
        'collaboration', 'presentation', 'negotiation', 'mentoring', 'coaching',
    ]

    # Job types
    JOB_TYPES = [
        'full-time', 'part-time', 'contract', 'freelance', 'internship', 'temporary',
        'remote', 'hybrid', 'on-site', 'onsite',
    ]

    # Education levels
    EDUCATION_LEVELS = [
        'high school', 'bachelor', 'master', 'phd', 'doctorate', 'mba',
        'associate', 'certificate', 'diploma',
    ]

    def __init__(self):
        self.tech_skill_regexes = [re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE) for skill in self.TECHNICAL_SKILLS]
        self.soft_skill_regexes = [re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE) for skill in self.SOFT_SKILLS]
        self.job_type_regexes = [re.compile(r'\b' + re.escape(jt) + r'\b', re.IGNORECASE) for jt in self.JOB_TYPES]
        self.education_regexes = [re.compile(r'\b' + re.escape(edu) + r'\b', re.IGNORECASE) for edu in self.EDUCATION_LEVELS]

    def parse_text(self, text: str) -> ParsedJobDescription:
        """Parse job description text and extract structured data."""
        parsed = ParsedJobDescription(raw_text=text)
        text_lower = text.lower()

        # Extract job title (heuristic: first line or lines with common title keywords)
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 100:
                # Likely a title if it contains common job title keywords
                title_keywords = ['engineer', 'developer', 'manager', 'analyst', 'designer', 'specialist', 'consultant', 'director', 'lead', 'senior', 'junior']
                if any(keyword in line_lower for keyword in title_keywords):
                    parsed.title = line
                    break
                elif not line and len(line.split()) >= 2:
                    # Fallback: first non-empty line with 2+ words
                    parsed.title = line
                    break

        # Extract location (heuristic: patterns like "City, State" or "Remote")
        location_patterns = [
            r'[A-Z][a-z]+,\s*[A-Z]{2}',  # City, State
            r'[A-Z][a-z]+,\s*[A-Z][a-z]+',  # City, Country
            r'\bremote\b',
            r'\bhybrid\b',
        ]
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                parsed.location = match.group().strip()
                break

        # Extract required skills
        required_section = self._extract_section(text, ['requirements', 'required', 'qualifications', 'must have'])
        if required_section:
            for skill, regex in zip(self.TECHNICAL_SKILLS, self.tech_skill_regexes):
                if regex.search(required_section):
                    parsed.required_skills.append(skill)

        # Extract preferred skills
        preferred_section = self._extract_section(text, ['preferred', 'nice to have', 'bonus', 'plus'])
        if preferred_section:
            for skill, regex in zip(self.TECHNICAL_SKILLS, self.tech_skill_regexes):
                if regex.search(preferred_section) and skill not in parsed.required_skills:
                    parsed.preferred_skills.append(skill)

        # Extract experience years
        parsed.experience_years = self._extract_experience(text)

        # Extract education level
        for edu, regex in zip(self.EDUCATION_LEVELS, self.education_regexes):
            if regex.search(text):
                parsed.education_level = edu
                break

        # Extract salary range
        salary_patterns = [
            r'\$[\d,]+ - \$[\d,]+',
            r'\$[\d,]+-\$[\d,]+',
            r'[\d,]+k - [\d,]+k',
            r'[\d,]+k-[\d,]+k',
        ]
        for pattern in salary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                parsed.salary_range = match.group().strip()
                break

        # Extract job type
        for jt, regex in zip(self.JOB_TYPES, self.job_type_regexes):
            if regex.search(text):
                parsed.job_type = jt
                break

        # Check if remote
        parsed.remote = bool(re.search(r'\bremote\b', text, re.IGNORECASE))

        return parsed

    def _extract_section(self, text: str, section_keywords: list[str]) -> str | None:
        """Extract a section of text based on keywords."""
        text_lower = text.lower()
        for keyword in section_keywords:
            # Look for the keyword followed by content until next section
            pattern = rf'{keyword}[:\s\n]+(.*?)(?=\n\s*\n|\n\s*[a-z]+[:\s]|\Z)'
            match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()
        return None

    def _extract_experience(self, text: str) -> int | None:
        """Extract years of experience requirement."""
        patterns = [
            r'(\d+)\+?\s*years?\s*(of\s*)?experience',
            r'experience\s*:\s*(\d+)\+?\s*years?',
            r'minimum\s*(\d+)\s*years?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue
        
        return None

    def parse(self, job_description: str) -> dict[str, Any]:
        """Parse job description and return structured data."""
        parsed = self.parse_text(job_description)
        
        return {
            "title": parsed.title,
            "location": parsed.location,
            "required_skills": parsed.required_skills,
            "preferred_skills": parsed.preferred_skills,
            "experience_years": parsed.experience_years,
            "education_level": parsed.education_level,
            "salary_range": parsed.salary_range,
            "job_type": parsed.job_type,
            "remote": parsed.remote,
        }
