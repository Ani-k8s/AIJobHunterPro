"""Resume Domain Models Module.

Defines Pydantic data models for structured resume profiles, contact details,
work experience, education, projects, skills, and certifications.
"""

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ContactInfo(BaseModel):
    """Candidate contact information domain model."""

    model_config = ConfigDict(extra="ignore")

    full_name: str = Field(default="", description="Full name of the candidate")
    email: str = Field(default="", description="Primary email address")
    phone: str = Field(default="", description="Primary phone number")
    location: str = Field(default="", description="City, State, or Country location")
    linkedin_url: str = Field(default="", description="LinkedIn profile URL")
    github_url: str = Field(default="", description="GitHub profile URL")
    portfolio_url: str = Field(default="", description="Personal portfolio or website URL")


class ExperienceItem(BaseModel):
    """Work experience entry model."""

    model_config = ConfigDict(extra="ignore")

    job_title: str = Field(default="", description="Job title or role designation")
    company: str = Field(default="", description="Company or organization name")
    location: str = Field(default="", description="Job location")
    start_date: str = Field(default="", description="Start date (YYYY-MM or string)")
    end_date: str = Field(default="", description="End date (YYYY-MM or 'Present')")
    is_current: bool = Field(default=False, description="Flag indicating if currently employed here")
    bullet_points: list[str] = Field(default_factory=list, description="Key achievements and duties")
    technologies: list[str] = Field(default_factory=list, description="Tech stack used in role")


class EducationItem(BaseModel):
    """Education entry model."""

    model_config = ConfigDict(extra="ignore")

    degree: str = Field(default="", description="Degree name (e.g. B.S., M.S.)")
    institution: str = Field(default="", description="University or college name")
    field_of_study: str = Field(default="", description="Major or area of specialization")
    start_date: str = Field(default="", description="Start date")
    end_date: str = Field(default="", description="End date or graduation year")
    gpa: str = Field(default="", description="GPA score if specified")


class ProjectItem(BaseModel):
    """Project entry model."""

    model_config = ConfigDict(extra="ignore")

    name: str = Field(default="", description="Project title")
    description: str = Field(default="", description="Project summary")
    link: str = Field(default="", description="Repository or live URL")
    technologies: list[str] = Field(default_factory=list, description="Technologies used")
    role: str = Field(default="", description="Role or contribution")


class CertificationItem(BaseModel):
    """Certification entry model."""

    model_config = ConfigDict(extra="ignore")

    name: str = Field(default="", description="Certification title")
    issuer: str = Field(default="", description="Issuing organization (e.g. AWS, CKA)")
    issue_date: str = Field(default="", description="Date of issuance")
    credential_id: str = Field(default="", description="Credential ID or verification link")


class ResumeProfile(BaseModel):
    """Complete structured Resume Profile domain entity."""

    model_config = ConfigDict(extra="ignore")

    contact_info: ContactInfo = Field(default_factory=ContactInfo)
    summary: str = Field(default="", description="Professional summary or objective")
    skills: list[str] = Field(default_factory=list, description="Normalized technical and soft skills")
    experience: list[ExperienceItem] = Field(default_factory=list, description="Work history entries")
    education: list[EducationItem] = Field(default_factory=list, description="Academic background entries")
    projects: list[ProjectItem] = Field(default_factory=list, description="Personal or professional projects")
    certifications: list[CertificationItem] = Field(default_factory=list, description="Professional certifications")
    raw_text: str = Field(default="", description="Unprocessed raw text extracted from document")
    version: str = Field(default="1.0.0", description="Schema version tag")
    parsed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict[str, Any]:
        """Convert resume profile into dictionary format."""
        return self.model_dump(mode="json")
