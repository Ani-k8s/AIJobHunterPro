"""Integration tests for Resume Intelligence Service."""

import asyncio
from pathlib import Path
import unittest

from app.config.settings import get_settings
from app.database.database import get_db_manager
from app.database.session import get_async_session_factory
from app.services.resume_intelligence_service import ResumeIntelligenceService


class TestResumeIntelligenceService(unittest.TestCase):
    """Integration test suite for Resume Intelligence pipeline."""

    def test_resume_intelligence_pipeline_execution(self):
        """Test full execution of Resume Intelligence pipeline."""
        tmp_dir = Path("data/cache/test_tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        sample_resume = tmp_dir / "master_resume.txt"
        sample_resume.write_text(
            "John Doe\nEmail: john@devops.org\nSkills: Python, Docker, AWS, Linux\n"
            "Summary: Cloud DevOps engineer experienced in AWS and CI/CD pipelines.\n"
            "Experience:\nDevOps Engineer at CloudCo\n- Managed AWS EC2 and Docker containers.",
            encoding="utf-8",
        )

        jd_text = "Looking for a DevOps Engineer proficient in Python, Docker, AWS, and Kubernetes."

        async def run_test():
            settings = get_settings()
            db_manager = get_db_manager(settings)
            await db_manager.init_schema()

            session_factory = get_async_session_factory(settings)

            async with session_factory() as session:
                service = ResumeIntelligenceService(model_name="qwen2.5:3b")
                result = await service.execute_pipeline(
                    master_resume_path=sample_resume,
                    job_description_input=jd_text,
                    company_name="CloudCo",
                    job_title="DevOps Engineer",
                    db_session=session,
                )

                self.assertGreater(result.ats_score, 0.0)
                self.assertNotEqual(result.tailored_summary, "")
                self.assertGreater(len(result.tailored_skills), 0)
                self.assertTrue(result.tailored_docx_path.exists())
                self.assertTrue(result.tailored_pdf_path.exists())
                self.assertTrue(result.cover_letter_path.exists())
                self.assertIsNotNone(result.db_record_id)

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
