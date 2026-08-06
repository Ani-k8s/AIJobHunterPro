"""Applicant Tracking System (ATS) Keyword Matcher Module.

Calculates deterministic keyword overlap, skill gap analysis, and ATS match scores
between candidate resumes and job descriptions.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from app.resume.models import ResumeProfile


@dataclass
class ATSMatchResult:
    """Dataclass holding complete ATS match analytics."""

    ats_score: float  # 0.0 to 100.0
    keyword_score: float  # 0.0 to 100.0
    matched_keywords: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)


class ATSMatcher:
    """Calculates ATS keyword matching and skill gap metrics."""

    # Common Stop words to exclude from keyword extraction
    STOP_WORDS = {
        "the", "and", "to", "of", "a", "in", "for", "is", "on", "that", "by", "this",
        "with", "i", "you", "it", "not", "or", "be", "are", "from", "at", "as", "your",
        "all", "have", "new", "more", "an", "was", "we", "will", "home", "can", "us",
        "about", "if", "page", "my", "has", "search", "free", "but", "our", "one",
        "other", "do", "no", "information", "time", "they", "site", "he", "up", "may",
        "what", "which", "their", "news", "out", "use", "any", "there", "see", "only",
        "so", "his", "when", "contact", "here", "business", "who", "web", "also",
        "now", "help", "get", "pm", "view", "online", "first", "am", "been", "would",
        "how", "were", "me", "service", "some", "these", "click", "its", "like",
        "service", "than", "find", "date", "back", "top", "people", "had", "list",
        "name", "just", "over", "state", "year", "day", "into", "email", "two",
        "health", "world", "re", "next", "used", "go", "work", "last", "most",
        "buy", "data", "make", "them", "should", "product", "system", "post", "her",
        "city", "add", "policy", "number", "such", "please", "available", "must",
        "responsible", "requirements", "experience", "qualifications", "role",
        "team", "ability", "working", "strong", "preferred", "minimum", "years",
    }

    def extract_jd_keywords(self, jd_text: str) -> list[str]:
        """Extract significant technical and domain keywords from job description.

        Args:
            jd_text: Raw Job Description text string.

        Returns:
            list[str]: Ranked list of unique extracted keywords.
        """
        # Tokenize words
        words = re.findall(r"\b[a-zA-Z0-9+#.-]{2,}\b", jd_text.lower())
        filtered = [w for w in words if w not in self.STOP_WORDS and not w.isdigit()]

        # Term frequency counter
        freq: dict[str, int] = {}
        for word in filtered:
            freq[word] = freq.get(word, 0) + 1

        # Sort keywords by frequency
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [w[0] for w in sorted_words[:40]]

    def analyze(self, profile: ResumeProfile, job_description: str) -> ATSMatchResult:
        """Perform deterministic ATS keyword analysis.

        Args:
            profile: Candidate ResumeProfile instance.
            job_description: Job description text.

        Returns:
            ATSMatchResult: Evaluated match score, missing keywords, and skill gap.
        """
        logger.info("Executing ATS keyword analysis pass...")

        jd_keywords = self.extract_jd_keywords(job_description)
        resume_text_lower = (
            profile.raw_text + " " + " ".join(profile.skills) + " " + profile.summary
        ).lower()

        matched_keywords: list[str] = []
        missing_keywords: list[str] = []

        for kw in jd_keywords:
            pattern = rf"\b{re.escape(kw)}\b"
            if re.search(pattern, resume_text_lower):
                matched_keywords.append(kw.title() if len(kw) > 3 else kw.upper())
            else:
                missing_keywords.append(kw.title() if len(kw) > 3 else kw.upper())

        # Skill match evaluation
        profile_skills_lower = [s.lower() for s in profile.skills]
        matched_skills: list[str] = []
        missing_skills: list[str] = []

        for kw in jd_keywords:
            if any(kw in s or s in kw for s in profile_skills_lower):
                matched_skills.append(kw.title() if len(kw) > 3 else kw.upper())
            else:
                missing_skills.append(kw.title() if len(kw) > 3 else kw.upper())

        # Calculate Scores
        total_keywords = len(jd_keywords) or 1
        keyword_score = round((len(matched_keywords) / total_keywords) * 100.0, 1)

        # Overall ATS Score combines keyword density and profile completeness
        completeness = 85.0 if profile.skills and profile.experience else 50.0
        overall_score = round((keyword_score * 0.7) + (completeness * 0.3), 1)

        # Generate Actionable Recommendations
        recommendations: list[str] = []
        if missing_keywords:
            top_missing = missing_keywords[:5]
            recommendations.append(
                f"Incorporate missing key job terms into summary or skills: {', '.join(top_missing)}."
            )
        if overall_score < 70.0:
            recommendations.append(
                "Tailor work experience bullet points to more closely mirror job terminology."
            )
        else:
            recommendations.append(
                "High baseline match score. Optimize impact metrics in bullet points."
            )

        logger.success(f"ATS match analysis complete. Score: {overall_score}%")

        return ATSMatchResult(
            ats_score=overall_score,
            keyword_score=keyword_score,
            matched_keywords=matched_keywords,
            missing_keywords=missing_keywords,
            matched_skills=matched_skills[:15],
            missing_skills=missing_skills[:15],
            recommendations=recommendations,
        )
