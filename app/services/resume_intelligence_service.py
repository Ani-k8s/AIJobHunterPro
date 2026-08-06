"""Resume Intelligence Orchestrator Service Module.

Coordinates the complete end-to-end Resume Intelligence pipeline:
1. Master Resume Parsing
2. Job Description Reading (Text or HTTP URL)
3. ATS Keyword Analysis & Score Calculation
4. AI Tailoring (Summary, Experience Bullets, Skills) using qwen2.5:3b
5. Document Rendering (.docx and .pdf output)
6. Cover Letter Generation
7. SQLite Database Persistence & Version History Tracking
"""

import json
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.resume_intelligence_agent import ResumeIntelligenceAgent
from app.ats.matcher import ATSMatcher, ATSMatchResult
from app.config.constants import DATA_COVER_LETTERS_DIR, DATA_GENERATED_DIR
from app.cover_letter.generator import CoverLetterGenerator
from app.models.resume_history import GeneratedResumeRecord
from app.resume.document_renderer import DocumentRenderer
from app.resume.exporter import ResumeExporter
from app.resume.models import ResumeProfile
from app.resume.profile_builder import ResumeProfileBuilder


@dataclass
class ResumeIntelligenceResult:
    """Complete output payload for the Resume Intelligence pipeline."""

    ats_score: float
    matched_keywords: list[str]
    missing_keywords: list[str]
    skill_gap: dict[str, list[str]]
    tailored_summary: str
    tailored_skills: list[str]
    tailored_profile: ResumeProfile
    tailored_docx_path: Path
    tailored_pdf_path: Path
    cover_letter_path: Path
    cover_letter_text: str
    db_record_id: int | None = None
    version: str = "v1.0"


class ResumeIntelligenceService:
    """High-level service orchestrating end-to-end Resume Intelligence features."""

    def __init__(
        self,
        model_name: str = "qwen2.5:3b",
        profile_builder: ResumeProfileBuilder | None = None,
        ats_matcher: ATSMatcher | None = None,
        agent: ResumeIntelligenceAgent | None = None,
        renderer: DocumentRenderer | None = None,
        cover_letter_generator: CoverLetterGenerator | None = None,
    ) -> None:
        """Initialize ResumeIntelligenceService.

        Args:
            model_name: LLM model tag (default: 'qwen2.5:3b').
            profile_builder: ResumeProfileBuilder instance.
            ats_matcher: ATSMatcher instance.
            agent: ResumeIntelligenceAgent instance.
            renderer: DocumentRenderer instance.
            cover_letter_generator: CoverLetterGenerator instance.
        """
        self.model_name = model_name
        self.profile_builder = profile_builder or ResumeProfileBuilder()
        self.ats_matcher = ats_matcher or ATSMatcher()
        self.agent = agent or ResumeIntelligenceAgent(model_name=model_name)
        self.renderer = renderer or DocumentRenderer()
        self.cover_letter_generator = cover_letter_generator or CoverLetterGenerator(model_name=model_name)

    def fetch_job_description(self, jd_input: str) -> str:
        """Fetch job description text from raw text string or HTTP/HTTPS URL.

        Args:
            jd_input: Raw job description text OR URL string starting with http(s)://.

        Returns:
            str: Resolved job description plain text string.
        """
        clean_input = jd_input.strip()
        if clean_input.startswith("http://") or clean_input.startswith("https://"):
            logger.info(f"Fetching Job Description from URL: {clean_input}")
            try:
                req = urllib.request.Request(
                    clean_input,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    # Clean HTML tags using regex
                    text = re.sub(r"<[^>]+>", " ", html_content)
                    text = re.sub(r"\s+", " ", text).strip()
                    logger.success("Job description fetched successfully from URL.")
                    return text[:4000]
            except Exception as err:
                logger.warning(f"Failed to fetch JD from URL: {err}. Using raw input as fallback.")

        return clean_input

    async def execute_pipeline(
        self,
        master_resume_path: str | Path,
        job_description_input: str,
        company_name: str = "Target Company",
        job_title: str = "Target Position",
        db_session: AsyncSession | None = None,
    ) -> ResumeIntelligenceResult:
        """Run the complete Resume Intelligence pipeline.

        Args:
            master_resume_path: Path to Master Resume (.pdf, .docx, or .txt).
            job_description_input: Text or URL of the target job description.
            company_name: Target company name.
            job_title: Target position title.
            db_session: Optional SQLAlchemy async session for persistence.

        Returns:
            ResumeIntelligenceResult: Complete result package.
        """
        logger.info("==================================================================")
        logger.info(f"Starting Resume Intelligence Execution Pipeline ({self.model_name})")
        logger.info("==================================================================")

        # Step 1: Parse Master Resume Document
        master_profile = self.profile_builder.build_from_file(master_resume_path)
        logger.info(f"Master Resume Parsed: Candidate '{master_profile.contact_info.full_name}'")

        # Step 2: Fetch & Resolve Job Description
        jd_text = self.fetch_job_description(job_description_input)

        # Step 3: Run ATS Keyword Analysis & Scoring
        ats_result: ATSMatchResult = self.ats_matcher.analyze(master_profile, jd_text)
        logger.info(f"Initial ATS Match Score: {ats_result.ats_score}%")

        # Step 4: AI Resume Tailoring (Summary, Experience, Skills) via Ollama qwen2.5:3b
        tailored_data = await self.agent.execute({
            "profile": master_profile,
            "job_description": jd_text,
            "missing_keywords": ats_result.missing_keywords,
        })

        # Step 5: Construct Updated Tailored ResumeProfile Model
        tailored_profile = master_profile.model_copy(deep=True)
        tailored_profile.summary = tailored_data["tailored_summary"]
        tailored_profile.experience = tailored_data["tailored_experience"]
        tailored_profile.skills = tailored_data["tailored_skills"]

        # Step 6: Render Tailored DOCX and PDF Files
        candidate_slug = (master_profile.contact_info.full_name or "Candidate").replace(" ", "_")
        docx_path = DATA_GENERATED_DIR / f"Tailored_Resume_{candidate_slug}.docx"
        pdf_path = DATA_GENERATED_DIR / f"Tailored_Resume_{candidate_slug}.pdf"

        self.renderer.render_docx(tailored_profile, docx_path)
        self.renderer.render_pdf(tailored_profile, pdf_path)

        # Step 7: Generate Cover Letter
        cover_letter_filename = f"Cover_Letter_{candidate_slug}.txt"
        cover_text, cover_path = await self.cover_letter_generator.generate_cover_letter(
            profile=tailored_profile,
            job_description=jd_text,
            output_filename=cover_letter_filename,
        )

        # Step 8: Version & Database Persistence (SQLite)
        db_record_id: int | None = None
        version_str = "v1.0"

        if db_session:
            try:
                record = GeneratedResumeRecord(
                    master_resume_path=str(master_resume_path),
                    job_title=job_title,
                    company_name=company_name,
                    job_description_raw=jd_text,
                    ats_score=ats_result.ats_score,
                    missing_keywords_json=json.dumps(ats_result.missing_keywords),
                    skill_gap_json=json.dumps({
                        "matched_skills": ats_result.matched_skills,
                        "missing_skills": ats_result.missing_skills,
                    }),
                    tailored_summary=tailored_profile.summary,
                    tailored_resume_json=ResumeExporter.to_json(tailored_profile),
                    tailored_docx_path=str(docx_path),
                    tailored_pdf_path=str(pdf_path),
                    cover_letter_path=str(cover_path),
                    cover_letter_text=cover_text,
                    version=version_str,
                )
                db_session.add(record)
                await db_session.flush()
                db_record_id = record.id
                logger.success(f"Persisted generated resume record to SQLite database (ID: {db_record_id})")
            except Exception as err:
                logger.error(f"Failed to persist resume generation history to database: {err}")

        logger.success("==================================================================")
        logger.success(f"Resume Intelligence Pipeline Completed Successfully! Score: {ats_result.ats_score}%")
        logger.success("==================================================================")

        return ResumeIntelligenceResult(
            ats_score=ats_result.ats_score,
            matched_keywords=ats_result.matched_keywords,
            missing_keywords=ats_result.missing_keywords,
            skill_gap={
                "matched_skills": ats_result.matched_skills,
                "missing_skills": ats_result.missing_skills,
            },
            tailored_summary=tailored_profile.summary,
            tailored_skills=tailored_profile.skills,
            tailored_profile=tailored_profile,
            tailored_docx_path=docx_path,
            tailored_pdf_path=pdf_path,
            cover_letter_path=cover_path,
            cover_letter_text=cover_text,
            db_record_id=db_record_id,
            version=version_str,
        )
