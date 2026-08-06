"""Resume Profile Builder Orchestrator Module.

Coordinates document parsing, entity extraction, data normalization,
and schema validation to construct structured ResumeProfile domain models.
"""

from pathlib import Path

from loguru import logger

from app.resume.extractor import ResumeExtractor
from app.resume.models import ResumeProfile
from app.resume.normalizer import ResumeNormalizer
from app.resume.parser import ResumeParserFactory
from app.resume.validator import ResumeValidator, ValidationResult


class ResumeProfileBuilder:
    """High-level builder pipeline assembling complete ResumeProfile objects."""

    def __init__(
        self,
        extractor: ResumeExtractor | None = None,
        normalizer: ResumeNormalizer | None = None,
        validator: ResumeValidator | None = None,
    ) -> None:
        """Initialize ResumeProfileBuilder.

        Args:
            extractor: Optional ResumeExtractor instance.
            normalizer: Optional ResumeNormalizer instance.
            validator: Optional ResumeValidator instance.
        """
        self.extractor = extractor or ResumeExtractor()
        self.normalizer = normalizer or ResumeNormalizer()
        self.validator = validator or ResumeValidator()

    def build_from_text(self, raw_text: str) -> ResumeProfile:
        """Construct a ResumeProfile from raw unparsed plain text.

        Args:
            raw_text: Extracted string content of resume.

        Returns:
            ResumeProfile: Normalized structured resume profile.
        """
        logger.info("Building ResumeProfile from raw text input...")

        # 1. Extract Entities
        contact = self.extractor.extract_contact_info(raw_text)
        skills = self.extractor.extract_skills(raw_text)
        summary = self.extractor.extract_summary(raw_text)
        experience = self.extractor.extract_experience(raw_text)
        education = self.extractor.extract_education(raw_text)
        certifications = self.extractor.extract_certifications(raw_text)

        # 2. Assemble Draft Profile
        profile = ResumeProfile(
            contact_info=contact,
            summary=summary,
            skills=skills,
            experience=experience,
            education=education,
            certifications=certifications,
            raw_text=raw_text,
        )

        # 3. Normalize Data
        normalized_profile = self.normalizer.normalize_profile(profile)

        # 4. Validate
        self.validator.validate(normalized_profile)

        return normalized_profile

    def build_from_file(self, file_path: str | Path) -> ResumeProfile:
        """Extract text from file and construct normalized ResumeProfile.

        Args:
            file_path: File path to resume document (.pdf, .docx, .txt).

        Returns:
            ResumeProfile: Normalized structured resume profile.
        """
        path = Path(file_path)
        logger.info(f"Parsing resume document from file: [bold cyan]{path}[/bold cyan]")

        # 1. Parse File Text
        parser = ResumeParserFactory.get_parser(path)
        raw_text = parser.parse(path)

        # 2. Build Profile from Text
        return self.build_from_text(raw_text)

    def validate_profile(self, profile: ResumeProfile) -> ValidationResult:
        """Validate an existing ResumeProfile instance."""
        return self.validator.validate(profile)
