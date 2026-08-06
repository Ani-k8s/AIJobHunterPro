"""Unit tests for Resume Engine (parser, extractor, normalizer, validator, exporter)."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.resume.exporter import ResumeExporter
from app.resume.extractor import ResumeExtractor
from app.resume.models import ContactInfo, ResumeProfile
from app.resume.normalizer import ResumeNormalizer
from app.resume.parser import ResumeParserFactory
from app.resume.validator import ResumeValidator


class TestResumeEngine(unittest.TestCase):
    """Test suite for Resume Engine components."""

    def test_resume_parser_factory_and_extractor(self):
        """Test parsing raw resume text via parser factory and extracting entities."""
        tmp_dir = Path("data/cache/test_tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        resume_file = tmp_dir / "sample_resume.txt"
        resume_file.write_text(
            "John Smith\nEmail: john.smith@cloudtech.org\nPhone: (555) 234-5678\n"
            "Summary:\nAccomplished SRE Engineer with expertise in Linux, Kubernetes, Terraform, and Python.\n"
            "Skills:\nPython, Linux, Kubernetes, Terraform, AWS, Prometheus\n"
            "Experience:\nSenior SRE at CloudTech\n- Managed Kubernetes clusters across multi-region AWS environments.",
            encoding="utf-8",
        )

        parser = ResumeParserFactory.get_parser(resume_file)
        cleaned_text = parser.parse(resume_file)
        self.assertIn("John Smith", cleaned_text)

        extractor = ResumeExtractor()
        contact_info = extractor.extract_contact_info(cleaned_text)
        skills = extractor.extract_skills(cleaned_text)

        self.assertEqual(contact_info.full_name, "John Smith")
        self.assertEqual(contact_info.email, "john.smith@cloudtech.org")
        self.assertIn("Python", skills)

    def test_resume_normalizer(self):
        """Test normalization of profile data."""
        normalizer = ResumeNormalizer()
        profile = ResumeProfile(
            contact_info=ContactInfo(
                full_name="  alice v. devops  ",
                email=" ALICE@EXAMPLE.COM ",
                phone=" 123-456-7890 ",
            ),
            skills=[" python ", " DOCKER ", "AWS", "python"],
        )
        normalized = normalizer.normalize_profile(profile)

        self.assertEqual(normalized.contact_info.full_name, "Alice V. Devops")
        self.assertEqual(normalized.contact_info.email, "alice@example.com")
        self.assertIn("Python", normalized.skills)

    def test_resume_validator(self):
        """Test resume completeness validation."""
        validator = ResumeValidator()
        valid_profile = ResumeProfile(
            contact_info=ContactInfo(full_name="Bob Engineer", email="bob@dev.io"),
            summary="Skilled Python developer.",
            skills=["Python", "FastAPI"],
        )
        val_res = validator.validate(valid_profile)
        self.assertTrue(val_res.is_valid)

        invalid_profile = ResumeProfile(
            contact_info=ContactInfo(full_name="", email=""),
        )
        invalid_res = validator.validate(invalid_profile)
        self.assertFalse(invalid_res.is_valid)

    def test_resume_exporter(self):
        """Test exporting profile to JSON."""
        exporter = ResumeExporter()
        profile = ResumeProfile(
            contact_info=ContactInfo(full_name="Charlie Engineer", email="charlie@test.com"),
            skills=["Python", "Docker"],
        )
        json_str = exporter.to_json(profile)
        self.assertIn("Charlie Engineer", json_str)
        self.assertIn("charlie@test.com", json_str)


if __name__ == "__main__":
    unittest.main()
