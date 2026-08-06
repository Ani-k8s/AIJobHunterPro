"""Cover Letter Generator Module.

Uses LLM AI provider (Ollama) and Jinja2 prompt templates to generate
customized, highly tailored cover letters for candidate job applications.
"""

from pathlib import Path

from loguru import logger

from app.ai.prompts import PromptTemplateLoader
from app.ai.providers.base import AIProvider
from app.ai.providers.ollama import OllamaProvider
from app.config.constants import DATA_COVER_LETTERS_DIR
from app.resume.models import ResumeProfile


class CoverLetterGenerator:
    """Generates tailored cover letters using LLMs and prompt templates."""

    def __init__(
        self,
        provider: AIProvider | None = None,
        prompt_loader: PromptTemplateLoader | None = None,
        model_name: str = "qwen2.5:3b",
    ) -> None:
        """Initialize CoverLetterGenerator.

        Args:
            provider: AIProvider strategy instance. Defaults to OllamaProvider(default_model="qwen2.5:3b").
            prompt_loader: PromptTemplateLoader instance.
            model_name: Default LLM model name.
        """
        self.provider = provider or OllamaProvider(default_model=model_name)
        self.prompt_loader = prompt_loader or PromptTemplateLoader()
        self.model_name = model_name

    async def generate_cover_letter(
        self,
        profile: ResumeProfile,
        job_description: str,
        output_filename: str | None = None,
    ) -> tuple[str, Path]:
        """Generate tailored cover letter text and save to data/cover_letters/.

        Args:
            profile: Candidate ResumeProfile instance.
            job_description: Target job description text.
            output_filename: Optional output filename (e.g. 'Cover_Letter_Google.txt').

        Returns:
            tuple[str, Path]: (cover_letter_text, saved_file_path)
        """
        logger.info(f"Generating cover letter via {self.provider.provider_name} (Model: {self.model_name})...")

        # 1. Format Prompt Template
        prompt_text = self.prompt_loader.load_prompt(
            "cover_letter.jinja2",
            candidate_name=profile.contact_info.full_name or "Applicant",
            candidate_email=profile.contact_info.email or "",
            candidate_phone=profile.contact_info.phone or "",
            candidate_skills=", ".join(profile.skills),
            candidate_summary=profile.summary or "Experienced Software Engineer",
            job_description=job_description,
        )

        # 2. Execute Prompt via LLM
        try:
            response = await self.provider.generate(
                prompt=prompt_text,
                model=self.model_name,
                temperature=0.7,
            )
            cover_letter_text = response.content.strip()
        except Exception as err:
            logger.warning(f"LLM Cover Letter generation failed: {err}. Using rule-based template fallback.")
            cover_letter_text = (
                f"Dear Hiring Manager,\n\n"
                f"I am writing to express my strong enthusiasm for this position. "
                f"With my background in {', '.join(profile.skills[:4])}, I am confident in my ability "
                f"to make an immediate impact on your engineering team.\n\n"
                f"Sincerely,\n{profile.contact_info.full_name or 'Candidate'}"
            )

        # 3. Save Cover Letter File
        filename = output_filename or f"Cover_Letter_{profile.contact_info.full_name.replace(' ', '_') or 'Candidate'}.txt"
        DATA_COVER_LETTERS_DIR.mkdir(parents=True, exist_ok=True)
        file_path = DATA_COVER_LETTERS_DIR / filename
        file_path.write_text(cover_letter_text, encoding="utf-8")

        logger.success(f"Cover letter successfully generated and saved to {file_path}")
        return cover_letter_text, file_path
