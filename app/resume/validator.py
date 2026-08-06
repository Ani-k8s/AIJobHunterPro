"""Resume Profile Validator Module.

Validates extracted resume profiles for completeness, checking mandatory fields
(Name, Email, Skills, Experience) and scoring profile quality.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from app.resume.models import ResumeProfile


@dataclass
class ValidationResult:
    """Validation report payload."""

    is_valid: bool
    completeness_score: float  # 0.0 to 100.0
    missing_fields: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)


class ResumeValidator:
    """Validates ResumeProfile against minimum required criteria."""

    EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

    def validate(self, profile: ResumeProfile) -> ValidationResult:
        """Validate candidate profile completeness and compute completeness score.

        Args:
            profile: Candidate ResumeProfile instance.

        Returns:
            ValidationResult: Validation report and completeness score.
        """
        missing_fields: list[str] = []
        warnings: list[str] = []
        score_components: float = 0.0

        # 1. Validate Full Name (Weight: 25%)
        if not profile.contact_info.full_name or len(profile.contact_info.full_name.strip()) < 2:
            missing_fields.append("full_name")
        else:
            score_components += 25.0

        # 2. Validate Email (Weight: 25%)
        if not profile.contact_info.email:
            missing_fields.append("email")
        elif not self.EMAIL_REGEX.match(profile.contact_info.email):
            warnings.append(f"Email '{profile.contact_info.email}' may be invalid.")
            score_components += 10.0
        else:
            score_components += 25.0

        # 3. Validate Skills (Weight: 25%)
        if not profile.skills:
            warnings.append("No technical skills were detected.")
        else:
            skill_score = min(25.0, len(profile.skills) * 2.5)
            score_components += skill_score

        # 4. Validate Experience / Projects (Weight: 25%)
        if not profile.experience and not profile.projects:
            warnings.append("No work experience or project entries detected.")
        else:
            score_components += 25.0

        # Final validity check: must have at least email or full_name
        is_valid = "full_name" not in missing_fields or "email" not in missing_fields

        result = ValidationResult(
            is_valid=is_valid,
            completeness_score=round(score_components, 1),
            missing_fields=missing_fields,
            warnings=warnings,
        )

        logger.info(
            f"Resume validation complete. Valid: {is_valid} | Score: {result.completeness_score}% | "
            f"Missing: {missing_fields}"
        )
        return result
