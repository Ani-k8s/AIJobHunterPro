"""User Profile Management Module.

Manages single-user profile configuration, setup wizard data collection,
master resume path management, preconfigured target preferences, and persistence.
"""

import json
from pathlib import Path
from typing import Any

from loguru import logger
from pydantic import BaseModel, Field

from app.config.constants import (
    DATA_BROWSER_PROFILES_DIR,
    DATA_GENERATED_DIR,
    DATA_RESUMES_DIR,
    USER_PROFILE_FILE,
)


class UserProfile(BaseModel):
    """Data model representing single user profile and application defaults."""

    first_run_completed: bool = Field(default=False, description="Flag indicating first-run wizard completed")

    # Personal Information
    full_name: str = Field(default="John Doe", description="Candidate Full Name")
    email: str = Field(default="john.doe@example.com", description="Candidate Contact Email")
    phone: str = Field(default="+1 (555) 019-2831", description="Candidate Phone Number")
    linkedin_url: str = Field(default="https://linkedin.com/in/johndoe", description="Candidate LinkedIn URL")
    github_url: str = Field(default="https://github.com/johndoe", description="Candidate GitHub Profile URL")
    portfolio_url: str = Field(default="https://johndoe.dev", description="Candidate Portfolio URL")

    # Job Preferences
    primary_role: str = Field(default="DevOps Engineer", description="Primary Target Role")
    secondary_roles: list[str] = Field(
        default=[
            "Senior DevOps Engineer",
            "Cloud Engineer",
            "Platform Engineer",
            "Site Reliability Engineer",
            "Infrastructure Engineer",
            "AWS DevOps Engineer",
            "Azure DevOps Engineer",
            "Kubernetes Engineer",
            "CI/CD Engineer",
        ],
        description="Secondary Target Roles",
    )
    preferred_experience: str = Field(default="8+ Years", description="Target Experience Level")
    preferred_locations: list[str] = Field(
        default=["Remote", "Bangalore", "Hyderabad", "Pune", "Chennai", "Noida"],
        description="Target Locations",
    )
    employment_type: str = Field(default="Full Time", description="Target Employment Type")
    preferred_salary: str = Field(default="$130,000 - $180,000", description="Target Salary Range")
    preferred_companies: list[str] = Field(default=[], description="Target Preferred Companies")
    excluded_companies: list[str] = Field(default=[], description="Excluded/Blacklisted Companies")

    # System & Master File Paths
    master_resume_path: str = Field(
        default=str(DATA_RESUMES_DIR / "master_resume.txt"),
        description="Permanent Master Resume Absolute File Path",
    )
    browser_profile_folder: str = Field(
        default=str(DATA_BROWSER_PROFILES_DIR), description="Browser Profile Session Path"
    )
    output_folder: str = Field(
        default=str(DATA_GENERATED_DIR), description="Generated Tailored Documents Path"
    )

    # Local AI Settings
    ollama_host: str = Field(default="http://localhost:11434", description="Ollama Server URL")
    ollama_model: str = Field(default="qwen2.5:3b", description="Ollama Model Identifier")

    # Dynamic AI Preferences / History Memory
    preferred_cover_letter_style: str = Field(
        default="Professional & Impactful", description="Cover Letter Tone Style"
    )
    frequently_applied_companies: list[str] = Field(default=[], description="Company application history count")


def load_user_profile() -> UserProfile:
    """Load user profile from JSON file or return preconfigured defaults."""
    if USER_PROFILE_FILE.exists():
        try:
            data = json.loads(USER_PROFILE_FILE.read_text(encoding="utf-8"))
            return UserProfile(**data)
        except Exception as err:
            logger.warning(f"Failed to load user profile from {USER_PROFILE_FILE}: {err}. Resetting to default.")

    # Return default preconfigured profile
    profile = UserProfile()
    return profile


def save_user_profile(profile: UserProfile) -> None:
    """Persist user profile to JSON configuration file."""
    try:
        USER_PROFILE_FILE.parent.mkdir(parents=True, exist_ok=True)
        USER_PROFILE_FILE.write_text(
            json.dumps(profile.model_dump(), indent=2), encoding="utf-8"
        )
        logger.success(f"User profile saved to {USER_PROFILE_FILE}")
    except Exception as err:
        logger.error(f"Failed to save user profile to {USER_PROFILE_FILE}: {err}")


def is_first_run() -> bool:
    """Check whether first-run setup wizard has been completed."""
    if not USER_PROFILE_FILE.exists():
        return True
    profile = load_user_profile()
    return not profile.first_run_completed
