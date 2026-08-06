"""AI Prompts Management Module.

Provides prompt template loaders and namespace manager for Jinja2/Markdown system prompts.
"""

from pathlib import Path
from typing import Any

from loguru import logger

from app.config.constants import PROMPTS_DIR


class PromptTemplateLoader:
    """Utility for loading and formatting system prompt templates from disk."""

    def __init__(self, prompts_directory: Path = PROMPTS_DIR) -> None:
        """Initialize PromptTemplateLoader.

        Args:
            prompts_directory: Directory containing raw template files (.md, .txt, .jinja2).
        """
        self.prompts_directory = prompts_directory

    def load_prompt(self, template_name: str, **kwargs: Any) -> str:
        """Load prompt template from file and format placeholder variables.

        Args:
            template_name: File basename (e.g. 'tailor_resume.md').
            **kwargs: Key-value pairs for string formatting placeholders.

        Returns:
            str: Formatted prompt string.

        Raises:
            FileNotFoundError: If prompt template file does not exist.
        """
        prompt_path = self.prompts_directory / template_name
        if not prompt_path.exists():
            logger.error(f"Prompt template file not found: {prompt_path}")
            raise FileNotFoundError(f"Prompt template '{template_name}' not found at {prompt_path}")

        raw_text = prompt_path.read_text(encoding="utf-8")
        if kwargs:
            try:
                return raw_text.format(**kwargs)
            except KeyError as err:
                logger.warning(f"Missing variable formatting prompt template '{template_name}': {err}")
                return raw_text

        return raw_text


__all__ = ["PromptTemplateLoader"]
