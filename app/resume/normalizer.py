"""Resume Data Normalizer Module.

Normalizes raw extracted candidate data: canonicalizing skill tech terms,
lowercasing emails, standardizing phone formats, and trimming control characters.
"""

import re
from typing import Any

from loguru import logger

from app.resume.models import ResumeProfile


class ResumeNormalizer:
    """Normalizes extracted ResumeProfile fields into canonical forms."""

    # Canonical Tech Skill Aliases
    SKILL_ALIASES: dict[str, str] = {
        "k8s": "Kubernetes",
        "kube": "Kubernetes",
        "aws": "AWS", "amazon web services": "AWS",
        "gcp": "GCP", "google cloud": "GCP", "google cloud platform": "GCP",
        "azure": "Azure", "microsoft azure": "Azure",
        "python3": "Python", "py": "Python",
        "js": "JavaScript", "ts": "TypeScript",
        "golang": "Go",
        "postgres": "PostgreSQL", "postgresql": "PostgreSQL",
        "mongo": "MongoDB", "mongodb": "MongoDB",
        "docker": "Docker",
        "terraform": "Terraform",
        "ansible": "Ansible",
        "prometheus": "Prometheus",
        "grafana": "Grafana",
        "cicd": "CI/CD", "ci/cd": "CI/CD",
        "rest": "REST APIs", "restful": "REST APIs", "rest api": "REST APIs",
    }

    def normalize_email(self, email: str) -> str:
        """Format email to clean lowercase."""
        return email.strip().lower()

    def normalize_phone(self, phone: str) -> str:
        """Standardize phone number digits."""
        digits = re.sub(r"[^\d+]", "", phone)
        if len(digits) == 10:
            return f"+1-{digits[:3]}-{digits[3:6]}-{digits[6:]}"
        return digits if digits else phone.strip()

    def normalize_skills(self, skills: list[str]) -> list[str]:
        """Deduplicate skills and map tech acronyms to canonical display names."""
        normalized: set[str] = set()

        for skill in skills:
            clean = skill.strip()
            lower_clean = clean.lower()

            if lower_clean in self.SKILL_ALIASES:
                normalized.add(self.SKILL_ALIASES[lower_clean])
            else:
                # Capitalize first letter of each word
                normalized.add(clean.title() if len(clean) > 3 and not clean.isupper() else clean)

        return sorted(list(normalized))

    def normalize_profile(self, profile: ResumeProfile) -> ResumeProfile:
        """Normalize all fields of a ResumeProfile instance.

        Args:
            profile: Input ResumeProfile instance.

        Returns:
            ResumeProfile: Normalized profile instance.
        """
        logger.debug("Normalizing resume profile fields...")

        # 1. Normalize Contact Details
        if profile.contact_info.email:
            profile.contact_info.email = self.normalize_email(profile.contact_info.email)
        if profile.contact_info.phone:
            profile.contact_info.phone = self.normalize_phone(profile.contact_info.phone)
        if profile.contact_info.full_name:
            profile.contact_info.full_name = profile.contact_info.full_name.strip().title()

        # 2. Normalize Skills
        if profile.skills:
            profile.skills = self.normalize_skills(profile.skills)

        # 3. Clean Text Whitespace in Summary
        if profile.summary:
            profile.summary = re.sub(r"\s+", " ", profile.summary).strip()

        # 4. Clean Experience Bullet Points
        for exp in profile.experience:
            exp.job_title = exp.job_title.strip().title()
            exp.bullet_points = [re.sub(r"\s+", " ", b).strip() for b in exp.bullet_points if b.strip()]

        logger.debug("Resume profile normalization complete.")
        return profile
