from pydantic import BaseModel, Field


class JobDescriptionParseRequest(BaseModel):
    job_description: str = Field(..., min_length=10, description="The job description text to parse")


class JobDescriptionParseResponse(BaseModel):
    title: str | None
    location: str | None
    required_skills: list[str]
    preferred_skills: list[str]
    experience_years: int | None
    education_level: str | None
    salary_range: str | None
    job_type: str | None
    remote: bool
