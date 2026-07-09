"""Resume parser for extracting structured data from PDF/DOCX files."""

import re
from typing import Any
from dataclasses import dataclass


@dataclass
class ParsedResume:
    """Structured data extracted from a resume."""
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    skills: list[str] = None
    experience_years: int | None = None
    education: list[dict[str, Any]] = None
    raw_text: str = ""

    def __post_init__(self):
        if self.skills is None:
            self.skills = []
        if self.education is None:
            self.education = []


class ResumeParser:
    """Parse resume files to extract structured information."""

    # Common email pattern
    EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    # Phone patterns (US and international)
    PHONE_PATTERNS = [
        r'\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',  # US format
        r'\+?[0-9]{1,3}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}',  # International
    ]
    
    # Common technical skills keywords
    COMMON_SKILLS = [
        'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin',
        'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'rails',
        'sql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible',
        'git', 'jenkins', 'ci/cd', 'agile', 'scrum', 'jira',
        'machine learning', 'data science', 'deep learning', 'nlp', 'ai',
        'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
        'html', 'css', 'typescript', 'graphql', 'rest', 'api',
    ]

    def __init__(self):
        self.email_regex = re.compile(self.EMAIL_PATTERN, re.IGNORECASE)
        self.phone_regexes = [re.compile(pattern, re.IGNORECASE) for pattern in self.PHONE_PATTERNS]
        self.skill_regexes = [re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE) for skill in self.COMMON_SKILLS]

    def parse_text(self, text: str) -> ParsedResume:
        """Parse resume text and extract structured data."""
        parsed = ParsedResume(raw_text=text)
        
        # Extract email
        email_match = self.email_regex.search(text)
        if email_match:
            parsed.email = email_match.group().strip()
        
        # Extract phone
        for phone_regex in self.phone_regexes:
            phone_match = phone_regex.search(text)
            if phone_match:
                parsed.phone = phone_match.group().strip()
                break
        
        # Extract skills
        text_lower = text.lower()
        for skill, regex in zip(self.COMMON_SKILLS, self.skill_regexes):
            if regex.search(text):
                parsed.skills.append(skill)
        
        # Try to extract name (heuristic: first line or lines with "name" keyword)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and len(line.split()) >= 2 and len(line) < 50:
                # Likely a name if it doesn't contain common section headers
                if not any(header in line.lower() for header in ['experience', 'education', 'skills', 'contact', 'email', 'phone']):
                    parsed.full_name = line
                    break
        
        # Extract education (simple heuristic)
        education_keywords = ['university', 'college', 'school', 'institute', 'bachelor', 'master', 'phd', 'degree']
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                parsed.education.append({
                    'text': line.strip(),
                    'year': self._extract_year(line)
                })
        
        # Estimate experience years (heuristic based on experience section)
        parsed.experience_years = self._estimate_experience(text)
        
        return parsed
    
    def _extract_year(self, text: str) -> str | None:
        """Extract year from text."""
        year_match = re.search(r'\b(19|20)\d{2}\b', text)
        return year_match.group() if year_match else None
    
    def _estimate_experience(self, text: str) -> int | None:
        """Estimate years of experience from text."""
        # Look for patterns like "5 years experience", "5+ years", etc.
        exp_patterns = [
            r'(\d+)\+?\s*years?\s*(of\s*)?experience',
            r'experience\s*:\s*(\d+)\+?\s*years?',
        ]
        
        for pattern in exp_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue
        
        return None

    def parse_file(self, file_path: str, content: bytes, mime_type: str) -> ParsedResume:
        """Parse resume file and extract structured data."""
        if mime_type == 'application/pdf':
            return self._parse_pdf(content)
        elif mime_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword']:
            return self._parse_docx(content)
        else:
            # Fallback: try to decode as text
            try:
                text = content.decode('utf-8')
                return self.parse_text(text)
            except UnicodeDecodeError:
                return ParsedResume(raw_text="")
    
    def _parse_pdf(self, content: bytes) -> ParsedResume:
        """Parse PDF file content."""
        try:
            import PyPDF2
            from io import BytesIO
            
            pdf_file = BytesIO(content)
            reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            return self.parse_text(text)
        except ImportError:
            # PyPDF2 not available, return empty parsed resume
            return ParsedResume(raw_text="")
        except Exception:
            return ParsedResume(raw_text="")
    
    def _parse_docx(self, content: bytes) -> ParsedResume:
        """Parse DOCX file content."""
        try:
            from docx import Document
            from io import BytesIO
            
            doc_file = BytesIO(content)
            doc = Document(doc_file)
            
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return self.parse_text(text)
        except ImportError:
            # python-docx not available, return empty parsed resume
            return ParsedResume(raw_text="")
        except Exception:
            return ParsedResume(raw_text="")
