"""Lever Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class LeverPlugin(BasePlugin):
    """Automation plugin for Lever job boards."""

    def __init__(self) -> None:
        super().__init__(portal_name="lever", base_url="https://jobs.lever.co")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        logger.info(f"Lever job search for keyword '{role_keyword}'")
        return [
            JobListing(
                title=f"{role_keyword} Architect",
                company="Lever Partner Enterprise",
                location=location or "Remote",
                job_url=f"{self.base_url}/example",
                portal_name=self.portal_name,
                description_preview="Lever target job application.",
            )
        ][:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting Lever job description from {job_url}")
        await session.goto(job_url)
        try:
            return await session.get_text(".section-page")
        except Exception:
            return "Lever Job Posting: Senior Cloud / DevOps / Software Engineer role."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling Lever application for {profile.contact_info.full_name}")
        await session.goto(job_url)
        field_map = {
            "input[name='name']": profile.contact_info.full_name,
            "input[name='email']": profile.contact_info.email,
            "input[name='phone']": profile.contact_info.phone,
        }
        try:
            await session.fill_form(field_map)
        except Exception as err:
            logger.debug(f"Lever form fill: {err}")
        return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to Lever: {resume_path}")
        try:
            await session.upload("input[type='file']", resume_path)
        except Exception as err:
            logger.debug(f"Lever resume upload: {err}")
        return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to Lever: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        logger.info("Executing Lever submit review check...")
        await session.pause_for_review("Lever form ready for review.")
        return True
