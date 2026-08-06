"""Abstract Base Portal Plugin Interface.

Defines the standard operational lifecycle that all job portal plugins must implement:
1. Search jobs (`search_jobs`)
2. Extract Job Description (`extract_job_description`)
3. Fill application form (`fill_application`)
4. Upload resume document (`upload_resume`)
5. Upload cover letter document (`upload_cover_letter`)
6. Pause for review & submit (`submit_application`)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.browser.session import BrowserSession
from app.resume.models import ResumeProfile


@dataclass
class JobListing:
    """Dataclass holding extracted job search result summary."""

    title: str
    company: str
    location: str
    job_url: str
    portal_name: str
    description_preview: str = ""
    additional_metadata: dict[str, Any] = field(default_factory=dict)


class BasePlugin(ABC):
    """Abstract Base Class for job portal automation plugins."""

    def __init__(self, portal_name: str, base_url: str) -> None:
        """Initialize BasePlugin.

        Args:
            portal_name: Unique identifier string for the portal (e.g. 'linkedin', 'greenhouse').
            base_url: Base domain or portal target URL.
        """
        self.portal_name = portal_name
        self.base_url = base_url

    @abstractmethod
    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        """Search for job listings on the target portal.

        Args:
            session: Active BrowserSession instance.
            role_keyword: Engineering target title/keyword (e.g. 'DevOps Engineer').
            location: Optional geographic location constraint.
            limit: Maximum number of listings to return.

        Returns:
            list[JobListing]: List of discovered job listings.
        """
        pass

    @abstractmethod
    async def extract_job_description(
        self, session: BrowserSession, job_url: str
    ) -> str:
        """Extract full raw job description text from a job page URL.

        Args:
            session: Active BrowserSession instance.
            job_url: Target job posting URL.

        Returns:
            str: Full unformatted job description text.
        """
        pass

    @abstractmethod
    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        """Fill out candidate details on the application form.

        Args:
            session: Active BrowserSession instance.
            job_url: Application page URL.
            profile: Parsed ResumeProfile of candidate.
            custom_fields: Optional additional key-value overrides.

        Returns:
            bool: True if form filled successfully without error.
        """
        pass

    @abstractmethod
    async def upload_resume(
        self, session: BrowserSession, resume_path: Path
    ) -> bool:
        """Upload tailored resume document to the application form.

        Args:
            session: Active BrowserSession instance.
            resume_path: Path to DOCX or PDF file.

        Returns:
            bool: True if upload succeeded.
        """
        pass

    @abstractmethod
    async def upload_cover_letter(
        self, session: BrowserSession, cover_letter_path: Path
    ) -> bool:
        """Upload generated cover letter document or paste text.

        Args:
            session: Active BrowserSession instance.
            cover_letter_path: Path to cover letter file.

        Returns:
            bool: True if upload succeeded.
        """
        pass

    @abstractmethod
    async def submit_application(self, session: BrowserSession) -> bool:
        """Execute final submission pass after mandatory human review.

        Args:
            session: Active BrowserSession instance.

        Returns:
            bool: True if submission completed successfully.
        """
        pass
