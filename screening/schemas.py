from pydantic import BaseModel, Field, ConfigDict

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class JobD(StrictModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None = Field(ge=0)
    education_requirements: list[str]
    responsibilities: list[str]

class Experience(StrictModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)

class Resume(StrictModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = Field(default=None, ge=0)
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

class MatchDetails(StrictModel):
    matching_skills: list[str]
    missing_important_skills: list[str]
    experience_requirement: str
    education_evidence: str
    evidence: list[str]
    verdict: str

class MatchResult(StrictModel):
    score: float = Field(ge=0, le=100)
    details: MatchDetails
