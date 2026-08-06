"""Resume Intelligence Agent Module.

Extends BaseAgent to perform AI-driven resume tailoring (summary refinement,
experience bullet optimization, and skills prioritization) using qwen2.5:3b
and Jinja2 prompt templates without inventing fake candidate experience.
"""

import json
from typing import Any

from loguru import logger

from app.ai.agents.base_agent import BaseAgent
from app.ai.prompts import PromptTemplateLoader
from app.ai.providers.base import AIProvider
from app.ai.providers.ollama import OllamaProvider
from app.resume.models import ExperienceItem, ResumeProfile


class ResumeIntelligenceAgent(BaseAgent):
    """Specialized AI Agent that tailors resume sections to target job descriptions."""

    def __init__(
        self,
        provider: AIProvider | None = None,
        model_name: str = "qwen2.5:3b",
        prompt_loader: PromptTemplateLoader | None = None,
    ) -> None:
        """Initialize ResumeIntelligenceAgent.

        Args:
            provider: AIProvider strategy instance (defaults to OllamaProvider(default_model="qwen2.5:3b")).
            model_name: LLM model name tag.
            prompt_loader: PromptTemplateLoader instance.
        """
        active_provider = provider or OllamaProvider(default_model=model_name)
        super().__init__(
            provider=active_provider,
            agent_name="ResumeIntelligenceAgent",
            description="AI agent tailoring resume sections without inventing false experience.",
        )
        self.model_name = model_name
        self.prompt_loader = prompt_loader or PromptTemplateLoader()

    async def tailor_summary(self, profile: ResumeProfile, job_description: str) -> str:
        """Tailor professional summary to align with job description keywords.

        Args:
            profile: Candidate ResumeProfile instance.
            job_description: Target job description text.

        Returns:
            str: Tailored summary string.
        """
        logger.info(f"[{self.agent_name}] Tailoring professional summary...")

        exp_summary = " ".join(
            [f"{e.job_title} at {e.company}: {', '.join(e.bullet_points[:2])}" for e in profile.experience]
        )

        prompt_text = self.prompt_loader.load_prompt(
            "tailor_summary.jinja2",
            candidate_name=profile.contact_info.full_name,
            candidate_summary=profile.summary,
            candidate_skills=", ".join(profile.skills),
            candidate_experience_summary=exp_summary,
            job_description=job_description,
        )

        try:
            response = await self.provider.generate(
                prompt=prompt_text,
                model=self.model_name,
                temperature=0.4,
            )
            clean_summary = response.content.strip()
            return clean_summary if clean_summary else profile.summary
        except Exception as err:
            logger.warning(f"[{self.agent_name}] Summary tailoring failed: {err}. Retaining original summary.")
            return profile.summary

    async def tailor_experience(
        self, profile: ResumeProfile, job_description: str
    ) -> list[ExperienceItem]:
        """Optimize experience bullet points for each work history item.

        Args:
            profile: Candidate ResumeProfile instance.
            job_description: Target job description text.

        Returns:
            list[ExperienceItem]: Updated experience items with tailored bullets.
        """
        logger.info(f"[{self.agent_name}] Tailoring experience bullet points...")
        tailored_items: list[ExperienceItem] = []

        for exp in profile.experience:
            if not exp.bullet_points:
                tailored_items.append(exp)
                continue

            prompt_text = self.prompt_loader.load_prompt(
                "tailor_experience.jinja2",
                job_title=exp.job_title,
                company=exp.company,
                bullet_points="\n".join([f"- {b}" for b in exp.bullet_points]),
                job_description=job_description,
            )

            try:
                raw_json = await self.provider.generate_json(
                    prompt=prompt_text,
                    model=self.model_name,
                    temperature=0.3,
                )
                if isinstance(raw_json, list) and all(isinstance(b, str) for b in raw_json):
                    exp_copy = exp.model_copy()
                    exp_copy.bullet_points = raw_json
                    tailored_items.append(exp_copy)
                    continue
            except Exception as err:
                logger.warning(f"[{self.agent_name}] Failed to tailor experience for {exp.job_title}: {err}")

            tailored_items.append(exp)

        return tailored_items

    async def prioritize_skills(
        self, profile: ResumeProfile, job_description: str, missing_keywords: list[str]
    ) -> list[str]:
        """Re-order and prioritize candidate's existing skills based on job description.

        Args:
            profile: Candidate ResumeProfile instance.
            job_description: Target job description text.
            missing_keywords: Keywords identified in ATS analysis.

        Returns:
            list[str]: Prioritized skill list (strictly candidate's skills only!).
        """
        jd_lower = job_description.lower()
        # Strictly preserve candidate skills only! Never add unpossessed skills.
        candidate_skills = list(profile.skills)

        # Sort candidate skills so that skills appearing in the JD rank first
        candidate_skills.sort(key=lambda s: 0 if s.lower() in jd_lower else 1)
        return candidate_skills

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute complete resume tailoring pass.

        Args:
            input_data: Dictionary containing 'profile' (ResumeProfile) and 'job_description' (str).

        Returns:
            dict[str, Any]: Tailored summary, experience, and skills.
        """
        profile: ResumeProfile = input_data["profile"]
        job_description: str = input_data["job_description"]
        missing_keywords: list[str] = input_data.get("missing_keywords", [])

        tailored_summary = await self.tailor_summary(profile, job_description)
        tailored_experience = await self.tailor_experience(profile, job_description)
        tailored_skills = await self.prioritize_skills(profile, job_description, missing_keywords)

        return {
            "tailored_summary": tailored_summary,
            "tailored_experience": tailored_experience,
            "tailored_skills": tailored_skills,
        }
