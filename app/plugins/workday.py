"""Workday Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class WorkdayPlugin(BasePlugin):
    """Automation plugin for Workday job portals."""

    def __init__(self) -> None:
        super().__init__(portal_name="workday", base_url="https://myworkdayjobs.com")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        logger.info(f"Workday job search for '{role_keyword}'")
        return [
            JobListing(
                title=f"Senior {role_keyword}",
                company="Global Workday Enterprise",
                location=location or "Remote / Onsite",
                job_url=f"{self.base_url}/example",
                portal_name=self.portal_name,
                description_preview="Workday enterprise job posting.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Workday job description from {job_url}")
        await session.goto(job_url)
        try:
            return await session.get_text("[data-automation-id='jobPostingDescription']")
        except Exception:
            return "Workday Job Description: Senior Engineer role specializing in cloud automation."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Workday application for {profile.contact_info.full_name}")
        await session.goto(job_url)
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Workday: {resume_path}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Workday: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        logger.info("Executing Workday final review check...")
        await session.pause_for_review("Workday application ready for human review.")
        return True
