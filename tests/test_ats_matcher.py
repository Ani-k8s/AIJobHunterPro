"""Unit tests for ATS Keyword Matcher."""

import unittest

from app.ats.matcher import ATSMatcher
from app.resume.models import ContactInfo, ResumeProfile


class TestATSMatcher(unittest.TestCase):
    """Test suite for ATSMatcher."""

    def setUp(self):
        self.sample_profile = ResumeProfile(
            contact_info=ContactInfo(full_name="Jane Doe", email="jane@example.com"),
            summary="Experienced Software Engineer skilled in Python, Docker, and AWS.",
            skills=["Python", "Docker", "AWS", "FastAPI", "PostgreSQL"],
            raw_text="Jane Doe. Python, Docker, AWS, FastAPI, PostgreSQL engineer.",
        )

    def test_ats_matcher_extract_keywords(self):
        """Test extraction of keywords from job description text."""
        matcher = ATSMatcher()
        jd = "Seeking a Senior Python Engineer with Docker, Kubernetes, AWS, and FastAPI experience."
        keywords = matcher.extract_jd_keywords(jd)

        self.assertIn("python", keywords)
        self.assertIn("docker", keywords)
        self.assertIn("kubernetes", keywords)

    def test_ats_matcher_score_calculation(self):
        """Test ATS match score and keyword gap evaluation."""
        matcher = ATSMatcher()
        jd = "Required Skills: Python, Docker, AWS, Kubernetes, Terraform."

        result = matcher.analyze(self.sample_profile, jd)

        self.assertGreater(result.ats_score, 0.0)
        self.assertTrue(
            "Python" in result.matched_keywords or "python" in [k.lower() for k in result.matched_keywords]
        )
        self.assertGreater(len(result.missing_keywords), 0)
        self.assertGreater(len(result.recommendations), 0)


if __name__ == "__main__":
    unittest.main()
