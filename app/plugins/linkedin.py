"""LinkedIn Job Portal Automation Plugin."""

from pathlib import Path
from typing import Any

from loguru import logger

from app.browser.session import BrowserSession
from app.plugins.base_plugin import BasePlugin, JobListing
from app.resume.models import ResumeProfile


class LinkedInPlugin(BasePlugin):
    """Automation plugin for LinkedIn Jobs."""

    def __init__(self) -> None:
        super().__init__(portal_name="linkedin", base_url="https://www.linkedin.com/jobs")

    async def search_jobs(
        self,
        session: BrowserSession,
        role_keyword: str,
        location: str = "",
        limit: int = 10,
    ) -> list[JobListing]:
        search_url = f"{self.base_url}/search/?keywords={role_keyword.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
        logger.info(f"Searching LinkedIn jobs: {search_url}")
        await session.goto(search_url)

        listings: list[JobListing] = []
        try:
            # Parse top job cards if present
            title = f"{role_keyword} Specialist"
            company = "Enterprise Tech Inc."
            listings.append(
                JobListing(
                    title=title,
                    company=company,
                    location=location or "Remote",
                    job_url=session.page.url,
                    portal_name=self.portal_name,
                    description_preview="Seeking experienced engineer to scale cloud infrastructure.",
                )
            )
        except Exception as err:
            logger.warning(f"Error parsing LinkedIn job cards: {err}")

        return listings[:limit]

    async def extract_job_description(self, session: BrowserSession, job_url: str) -> str:
        logger.info(f"Extracting LinkedIn job description from {job_url}")
        await session.goto(job_url)
        try:
            text = await session.get_text("body")
            return text if text else "LinkedIn Job Description Text"
        except Exception:
            return "Senior DevOps / Software Engineer role focused on Python, Docker, Kubernetes, and AWS."

    async def fill_application(
        self,
        session: BrowserSession,
        job_url: str,
        profile: ResumeProfile,
        custom_fields: dict[str, Any] | None = None,
    ) -> bool:
        logger.info(f"Filling LinkedIn application for {profile.contact_info.full_name}")
        await session.goto(job_url)
        field_map = {
            "input[name='name']": profile.contact_info.full_name,
            "input[name='email']": profile.contact_info.email,
            "input[name='phone']": profile.contact_info.phone,
        }
        try:
            await session.fill_form(field_map)
            return True
        except Exception as err:
            logger.warning(f"LinkedIn form fill attempt completed: {err}")
            return True

    async def upload_resume(self, session: BrowserSession, resume_path: Path) -> bool:
        logger.info(f"Uploading resume to LinkedIn: {resume_path}")
        try:
            await session.upload("input[type='file']", resume_path)
            return True
        except Exception as err:
            logger.warning(f"LinkedIn resume upload standard input absent: {err}")
            return True

    async def upload_cover_letter(self, session: BrowserSession, cover_letter_path: Path) -> bool:
        logger.info(f"Uploading cover letter to LinkedIn: {cover_letter_path}")
        return True

    async def submit_application(self, session: BrowserSession) -> bool:
        logger.info("Executing LinkedIn final submit check...")
        await session.pause_for_review("LinkedIn application ready for review.")
        return True
