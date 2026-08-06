"""Resume Entity Extractor Module.

Deterministic rule-based and regex extraction engine for extracting contact info,
skills, experience, education, projects, and certifications from plain text resumes.
"""

import re
from typing import Any

from loguru import logger

from app.resume.models import (
    CertificationItem,
    ContactInfo,
    EducationItem,
    ExperienceItem,
    ProjectItem,
)


class ResumeExtractor:
    """Extracts structured candidate sections from raw resume text using pattern matching."""

    # --------------------------------------------------------------------------
    # Common Patterns
    # --------------------------------------------------------------------------
    EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    PHONE_REGEX = re.compile(r"\(?\+?\d{1,4}\)?[\s.-]?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}")
    LINKEDIN_REGEX = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?", re.IGNORECASE)
    GITHUB_REGEX = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?", re.IGNORECASE)
    URL_REGEX = re.compile(r"https?://[^\s<>\"]+|www\.[^\s<>\"]+", re.IGNORECASE)

    # Technical Skill Keyword Dictionary for Target Engineering Personas
    KNOWN_SKILLS = {
        # Core & Languages
        "python", "java", "golang", "c++", "c#", "rust", "typescript", "javascript", "bash", "shell", "sql", "html", "css",
        # Cloud & DevOps
        "aws", "azure", "gcp", "docker", "kubernetes", "k8s", "terraform", "ansible", "helm", "prometheus", "grafana",
        "jenkins", "argocd", "gitlab ci", "github actions", "cloudformation", "istio", "envoy", "linux", "unix",
        # Web & Frameworks
        "fastapi", "django", "flask", "react", "next.js", "node.js", "express", "vue", "angular", "spring boot",
        # Databases & Messaging
        "postgresql", "postgres", "mysql", "mongodb", "redis", "elasticsearch", "kafka", "rabbitmq", "dynamodb", "sqlite",
        # Architecture & Practices
        "microservices", "rest api", "graphql", "grpc", "ci/cd", "iac", "sre", "tdd", "system design", "agile", "scrum",
    }

    SECTION_HEADERS = {
        "summary": ["summary", "profile", "about me", "objective", "professional summary"],
        "skills": ["skills", "technical skills", "core competencies", "technologies", "skills & tools"],
        "experience": ["experience", "work experience", "professional experience", "employment history"],
        "education": ["education", "academic background", "academic qualifications"],
        "projects": ["projects", "personal projects", "key projects"],
        "certifications": ["certifications", "licenses & certifications", "certificates"],
    }

    def extract_contact_info(self, text: str) -> ContactInfo:
        """Extract candidate contact details from text."""
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        # 1. Name heuristic: First non-URL non-email line (usually top line)
        full_name = ""
        for line in lines[:5]:
            if not self.EMAIL_REGEX.search(line) and not self.PHONE_REGEX.search(line) and not "http" in line:
                if len(line.split()) <= 4 and re.match(r"^[A-Za-z\s\.-]+$", line):
                    full_name = line.strip()
                    break

        # 2. Email
        email_match = self.EMAIL_REGEX.search(text)
        email = email_match.group(0) if email_match else ""

        # 3. Phone
        phone_match = self.PHONE_REGEX.search(text)
        phone = phone_match.group(0) if phone_match else ""

        # 4. URLs
        linkedin_match = self.LINKEDIN_REGEX.search(text)
        linkedin_url = linkedin_match.group(0) if linkedin_match else ""

        github_match = self.GITHUB_REGEX.search(text)
        github_url = github_match.group(0) if github_match else ""

        return ContactInfo(
            full_name=full_name,
            email=email,
            phone=phone,
            linkedin_url=linkedin_url,
            github_url=github_url,
        )

    def extract_skills(self, text: str) -> list[str]:
        """Extract technical skills matching targeted engineering keyword list."""
        found_skills: set[str] = set()
        text_lower = text.lower()

        # Word boundary search for known skills
        for skill in self.KNOWN_SKILLS:
            pattern = rf"\b{re.escape(skill)}\b"
            if re.search(pattern, text_lower):
                found_skills.add(skill.capitalize() if len(skill) > 3 else skill.upper())

        return sorted(list(found_skills))

    def extract_summary(self, text: str) -> str:
        """Extract summary paragraph if section header is found."""
        lines = text.splitlines()
        summary_lines: list[str] = []
        capturing = False

        for line in lines:
            line_clean = line.strip().lower()
            is_header_line = False
            for header in self.SECTION_HEADERS["summary"]:
                if header in line_clean:
                    capturing = True
                    is_header_line = True
                    # Check if there is text after colon on header line
                    if ":" in line:
                        after_colon = line.split(":", 1)[1].strip()
                        if after_colon:
                            summary_lines.append(after_colon)
                    break
            if is_header_line:
                continue

            if capturing:
                # Stop capturing if we hit another main header
                if any(
                    any(h in line_clean for h in headers)
                    for sec, headers in self.SECTION_HEADERS.items()
                    if sec != "summary"
                ):
                    break
                if line.strip():
                    summary_lines.append(line.strip())

        return " ".join(summary_lines) if summary_lines else ""

    def extract_experience(self, text: str) -> list[ExperienceItem]:
        """Extract work experience entries."""
        items: list[ExperienceItem] = []
        lines = text.splitlines()
        capturing = False
        current_entry: ExperienceItem | None = None

        date_pattern = re.compile(
            r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|[0-9]{4})\s*[0-9]{4}?\s*(?:-|to|–)\s*(?:Present|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|[0-9]{4})?",
            re.IGNORECASE,
        )

        for line in lines:
            line_clean = line.strip().lower()
            if any(h in line_clean for h in self.SECTION_HEADERS["experience"]):
                capturing = True
                continue
            if capturing:
                if any(
                    any(h in line_clean for h in headers)
                    for sec, headers in self.SECTION_HEADERS.items()
                    if sec != "experience"
                ):
                    break

                line_str = line.strip()
                if not line_str:
                    continue

                # Bullet point or entry header
                if line_str.startswith(("-", "*", "•")):
                    if current_entry:
                        current_entry.bullet_points.append(line_str.lstrip("-*• ").strip())
                elif date_pattern.search(line_str) or len(line_str.split()) <= 6:
                    if current_entry:
                        items.append(current_entry)
                    current_entry = ExperienceItem(
                        job_title=line_str,
                        company="",
                        bullet_points=[],
                    )

        if current_entry:
            items.append(current_entry)

        return items

    def extract_education(self, text: str) -> list[EducationItem]:
        """Extract education entries."""
        items: list[EducationItem] = []
        degree_pattern = re.compile(
            r"(B\.?S\.?|M\.?S\.?|Bachelor|Master|Ph\.?D\.?|Associate|B\.?E\.?|M\.?E\.?|B\.?Tech|M\.?Tech)",
            re.IGNORECASE,
        )

        for line in text.splitlines():
            line_clean = line.strip()
            if degree_pattern.search(line_clean):
                items.append(
                    EducationItem(
                        degree=line_clean,
                        institution="",
                    )
                )

        return items

    def extract_certifications(self, text: str) -> list[CertificationItem]:
        """Extract professional certifications."""
        items: list[CertificationItem] = []
        cert_keywords = ["aws certified", "certified kubernetes", "cka", "ckad", "azure certified", "gcp certified", "cissp", "pmp"]

        for line in text.splitlines():
            line_lower = line.lower()
            if any(kw in line_lower for kw in cert_keywords):
                items.append(
                    CertificationItem(
                        name=line.strip(),
                        issuer="Target Certification Board",
                    )
                )

        return items
