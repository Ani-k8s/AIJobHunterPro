"""Resume Engine Package.

Provides document parsing (PDF, DOCX, TXT), deterministic entity extraction,
canonical data normalization, completeness validation, and JSON serialization.
"""

from app.resume.exporter import ResumeExporter
from app.resume.extractor import ResumeExtractor
from app.resume.models import (
    CertificationItem,
    ContactInfo,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    ResumeProfile,
)
from app.resume.normalizer import ResumeNormalizer
from app.resume.parser import (
    BaseResumeParser,
    DOCXResumeParser,
    PDFResumeParser,
    ResumeError,
    ResumeParserFactory,
    ResumeParsingError,
    ResumeValidationError,
    TXTResumeParser,
    UnsupportedFormatError,
)
from app.resume.profile_builder import ResumeProfileBuilder
from app.resume.validator import ResumeValidator, ValidationResult

__all__ = [
    # Models
    "ResumeProfile",
    "ContactInfo",
    "ExperienceItem",
    "EducationItem",
    "ProjectItem",
    "CertificationItem",
    # Builder Pipeline
    "ResumeProfileBuilder",
    "ResumeExtractor",
    "ResumeNormalizer",
    "ResumeValidator",
    "ValidationResult",
    "ResumeExporter",
    # Parsing & Factory
    "ResumeParserFactory",
    "BaseResumeParser",
    "PDFResumeParser",
    "DOCXResumeParser",
    "TXTResumeParser",
    # Exceptions
    "ResumeError",
    "ResumeParsingError",
    "ResumeValidationError",
    "UnsupportedFormatError",
]
