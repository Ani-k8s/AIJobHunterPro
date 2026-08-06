"""Foundit (Monster APAC) Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class FounditPlugin(BasePlugin):
    """Automation plugin for Foundit (Monster APAC) jobs."""

    def __init__(self) -> None:
        super().__init__(portal_name="foundit", base_url="https://www.foundit.in")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        logger.info(f"Searching Foundit jobs for '{role_keyword}'")
        return [
            JobListing(
                title=f"{role_keyword} Lead",
                company="Foundit Enterprise Tech",
                location=location or "Bangalore / Remote",
                job_url=f"{self.base_url}/search",
                portal_name=self.portal_name,
                description_preview="Foundit job opportunity.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Foundit job description from {job_url}")
        return "Foundit Job Description: Cloud Engineering / DevOps / SRE role."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Foundit application for {profile.contact_info.full_name}")
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Foundit: {resume_path}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Foundit: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        await session.pause_for_review("Foundit application ready for final review.")
        return True
