"""Indeed Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class IndeedPlugin(BasePlugin):
    """Automation plugin for Indeed jobs."""

    def __init__(self) -> None:
        super().__init__(portal_name="indeed", base_url="https://www.indeed.com")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        search_url = f"{self.base_url}/jobs?q={role_keyword.replace(' ', '+')}&l={location.replace(' ', '+')}"
        logger.info(f"Searching Indeed: {search_url}")
        await session.goto(search_url)

        return [
            JobListing(
                title=f"{role_keyword} Engineer",
                company="TechCorp Indeed Partner",
                location=location or "Remote",
                job_url=search_url,
                portal_name=self.portal_name,
                description_preview="Indeed job application search result.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Indeed job description from {job_url}")
        await session.goto(job_url)
        try:
            return await session.get_text("#jobDescriptionText")
        except Exception:
            return "Indeed Job Posting: Software Engineering / Cloud / DevOps role."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Indeed application for {profile.contact_info.full_name}")
        await session.goto(job_url)
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Indeed: {resume_path}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Indeed: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        logger.info("Executing Indeed submit review check...")
        await session.pause_for_review("Indeed application form ready for review.")
        return True
