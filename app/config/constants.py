"""Application Constants Module.

Contains immutable application-wide constants, path configurations, system metadata,
and targeted engineering role categories for AI Job Hunter Pro.
"""

from pathlib import Path
from typing import Final

# ------------------------------------------------------------------------------
# System Metadata
# ------------------------------------------------------------------------------
APP_NAME: Final[str] = "AI Job Hunter Pro"
APP_VERSION: Final[str] = "1.0.0"
APP_DESCRIPTION: Final[str] = (
    "Production-grade AI automation desktop application for job discovery, "
    "resume tailoring, ATS scoring, and automated browser applications."
)
DEFAULT_ENCODING: Final[str] = "utf-8"

# ------------------------------------------------------------------------------
# Directory Paths Definition
# ------------------------------------------------------------------------------
# Resolves project root directory dynamically relative to app/config/constants.py
BASE_DIR: Final[Path] = Path(__file__).resolve().parent.parent.parent
APP_DIR: Final[Path] = BASE_DIR / "app"
DATA_DIR: Final[Path] = BASE_DIR / "data"
LOGS_DIR: Final[Path] = BASE_DIR / "logs"
PROMPTS_DIR: Final[Path] = BASE_DIR / "prompts"
DOCS_DIR: Final[Path] = BASE_DIR / "docs"
RESOURCES_DIR: Final[Path] = BASE_DIR / "resources"

# Data Subdirectories
DATA_JOBS_DIR: Final[Path] = DATA_DIR / "jobs"
DATA_RESUMES_DIR: Final[Path] = DATA_DIR / "resumes"
DATA_GENERATED_DIR: Final[Path] = DATA_DIR / "generated"
DATA_COVER_LETTERS_DIR: Final[Path] = DATA_DIR / "cover_letters"
DATA_BROWSER_DIR: Final[Path] = DATA_DIR / "browser"
DATA_DOWNLOADS_DIR: Final[Path] = DATA_DIR / "downloads"
DATA_SCREENSHOTS_DIR: Final[Path] = DATA_DIR / "screenshots"
DATA_CACHE_DIR: Final[Path] = DATA_DIR / "cache"
DATA_DATABASE_DIR: Final[Path] = DATA_DIR / "database"
DATA_EXPORTS_DIR: Final[Path] = DATA_DIR / "exports"
DATA_REPORTS_DIR: Final[Path] = DATA_DIR / "reports"
DATA_RESUME_VERSIONS_DIR: Final[Path] = DATA_DIR / "resume_versions"
DATA_BROWSER_PROFILES_DIR: Final[Path] = DATA_DIR / "browser_profiles"
USER_PROFILE_FILE: Final[Path] = DATA_DIR / "user_profile.json"

# ------------------------------------------------------------------------------
# Target User Profiles & Roles
# ------------------------------------------------------------------------------
ROLE_SOFTWARE_ENGINEER: Final[str] = "Software Engineer"
ROLE_DEVOPS_ENGINEER: Final[str] = "DevOps Engineer"
ROLE_CLOUD_ENGINEER: Final[str] = "Cloud Engineer"
ROLE_SRE_ENGINEER: Final[str] = "SRE Engineer"

TARGET_ROLES: Final[tuple[str, ...]] = (
    ROLE_SOFTWARE_ENGINEER,
    ROLE_DEVOPS_ENGINEER,
    ROLE_CLOUD_ENGINEER,
    ROLE_SRE_ENGINEER,
)

# ------------------------------------------------------------------------------
# Environment Constants
# ------------------------------------------------------------------------------
ENV_DEVELOPMENT: Final[str] = "development"
ENV_STAGING: Final[str] = "staging"
ENV_PRODUCTION: Final[str] = "production"
ENV_TESTING: Final[str] = "testing"
