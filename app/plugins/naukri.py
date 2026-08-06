"""Naukri Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class NaukriPlugin(BasePlugin):
    """Automation plugin for Naukri jobs."""

    def __init__(self) -> None:
        super().__init__(portal_name="naukri", base_url="https://www.naukri.com")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        logger.info(f"Searching Naukri jobs for '{role_keyword}'")
        return [
            JobListing(
                title=f"Senior {role_keyword}",
                company="Naukri Enterprise Client",
                location=location or "Hyderabad / Remote",
                job_url=f"{self.base_url}/job-listings-example",
                portal_name=self.portal_name,
                description_preview="Naukri portal job listing.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Naukri job description from {job_url}")
        return "Naukri Job Description: Software Engineer / DevOps / Cloud Specialist role."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Naukri application for {profile.contact_info.full_name}")
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Naukri: {resume_path}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Naukri: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        await session.pause_for_review("Naukri application form ready for review.")
        return True
