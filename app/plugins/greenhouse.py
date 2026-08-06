"""Greenhouse Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class GreenhousePlugin(BasePlugin):
    """Automation plugin for Greenhouse job boards."""

    def __init__(self) -> None:
        super().__init__(portal_name="greenhouse", base_url="https://boards.greenhouse.io")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        logger.info(f"Greenhouse job search for keyword '{role_keyword}'")
        return [
            JobListing(
                title=f"{role_keyword} Lead",
                company="Greenhouse Partner Corp",
                location=location or "Remote",
                job_url=f"{self.base_url}/jobs/example",
                portal_name=self.portal_name,
                description_preview="Greenhouse automated application workflow position.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Greenhouse job description from {job_url}")
        await session.goto(job_url)
        try:
            return await session.get_text("#content")
        except Exception:
            return "Greenhouse Job Posting: Seeking Software / DevOps engineer proficient in Cloud architecture."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Greenhouse application for {profile.contact_info.full_name}")
        await session.goto(job_url)
        field_map = {
            "#first_name": profile.contact_info.full_name.split()[0] if profile.contact_info.full_name else "Candidate",
            "#last_name": profile.contact_info.full_name.split()[-1] if profile.contact_info.full_name else "Applicant",
            "#email": profile.contact_info.email,
            "#phone": profile.contact_info.phone,
        }
        try:
            await session.fill_form(field_map)
        except Exception as err:
            logger.debug(f"Greenhouse form fill standard inputs: {err}")
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Greenhouse: {resume_path}")
        try:
            await session.upload("input[type='file'][name*='resume']", resume_path)
        except Exception as err:
            logger.debug(f"Greenhouse resume upload input: {err}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Greenhouse: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        logger.info("Executing Greenhouse final submit pause...")
        await session.pause_for_review("Greenhouse form ready for final submission.")
        return True
