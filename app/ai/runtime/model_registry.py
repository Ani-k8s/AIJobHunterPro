"""AI Model Registry & Recommendation Module.

Catalogues recommended LLM model profiles, verifies model availability,
and matches hardware RAM capabilities with optimal local LLM models.
"""

from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from app.ai.providers.base import ModelInfo


@dataclass
class ModelProfile:
    """Metadata profile describing a recommended model footprint."""

    name: str
    min_ram_gb: float
    recommended_ram_gb: float
    description: str
    size_category: str  # "tiny", "small", "medium", "large"


@dataclass
class ModelRecommendation:
    """Output recommendation payload."""

    recommended_model: str
    reasoning: str
    is_installed: bool
    fallback_model: str | None = None
    min_ram_gb: float = 8.0


# Standard Curated Model Profiles for AI Job Hunter tasks
KNOWN_MODEL_PROFILES: list[ModelProfile] = [
    ModelProfile(
        name="llama3:8b",
        min_ram_gb=8.0,
        recommended_ram_gb=16.0,
        description="Meta Llama 3 8B - Excellent balance for resume tailoring and ATS analysis.",
        size_category="medium",
    ),
    ModelProfile(
        name="mistral:7b",
        min_ram_gb=8.0,
        recommended_ram_gb=16.0,
        description="Mistral 7B - Fast and precise reasoning for cover letters and matching.",
        size_category="medium",
    ),
    ModelProfile(
        name="qwen2:7b",
        min_ram_gb=8.0,
        recommended_ram_gb=16.0,
        description="Qwen 2 7B - High performance structured output generation.",
        size_category="medium",
    ),
    ModelProfile(
        name="phi3:mini",
        min_ram_gb=4.0,
        recommended_ram_gb=8.0,
        description="Microsoft Phi-3 Mini (3.8B) - Lightweight model for low-RAM systems.",
        size_category="small",
    ),
    ModelProfile(
        name="gemma2:2b",
        min_ram_gb=4.0,
        recommended_ram_gb=6.0,
        description="Google Gemma 2 2B - Ultra lightweight footprint.",
        size_category="tiny",
    ),
    ModelProfile(
        name="llama3:70b",
        min_ram_gb=40.0,
        recommended_ram_gb=64.0,
        description="Meta Llama 3 70B - Enterprise flagship reasoning capabilities.",
        size_category="large",
    ),
]


class ModelRegistry:
    """Manages model catalog, existence verification, and hardware-based recommendations."""

    def __init__(self, profiles: list[ModelProfile] | None = None) -> None:
        """Initialize ModelRegistry with known model profiles."""
        self.profiles = profiles or KNOWN_MODEL_PROFILES

    def verify_model_exists(self, target_model: str, installed_models: list[ModelInfo]) -> bool:
        """Check if target model tag exists within installed models list.

        Args:
            target_model: Name of requested model tag (e.g. 'llama3:8b').
            installed_models: List of installed model info DTOs.

        Returns:
            bool: True if model is installed, False otherwise.
        """
        target_clean = target_model.lower().strip()
        for item in installed_models:
            name_clean = item.name.lower().strip()
            # Match exact tag or base model name before colon
            if name_clean == target_clean or name_clean.split(":")[0] == target_clean.split(":")[0]:
                return True
        return False

    def recommend_best_model(
        self,
        installed_models: list[ModelInfo],
        available_ram_gb: float,
    ) -> ModelRecommendation:
        """Recommend the optimal model based on available RAM and installed models.

        Args:
            installed_models: List of models currently installed on Ollama server.
            available_ram_gb: Amount of available system RAM in Gigabytes.

        Returns:
            ModelRecommendation: Selected model, reasoning, and installation status.
        """
        installed_names = [m.name.lower().strip() for m in installed_models]
        logger.debug(
            f"Evaluating model recommendations for {available_ram_gb:.1f}GB RAM. "
            f"Installed models: {installed_names}"
        )

        # 1. First priority: Check if any installed model fits system RAM specs
        if installed_models:
            for profile in self.profiles:
                if profile.min_ram_gb <= available_ram_gb:
                    for installed in installed_models:
                        if profile.name.split(":")[0] in installed.name.lower():
                            reasoning = (
                                f"Selected installed model '{installed.name}' matching "
                                f"available system memory ({available_ram_gb:.1f}GB RAM)."
                            )
                            logger.info(reasoning)
                            return ModelRecommendation(
                                recommended_model=installed.name,
                                reasoning=reasoning,
                                is_installed=True,
                                min_ram_gb=profile.min_ram_gb,
                            )

            # Fallback to first installed model if available RAM is constrained
            first_installed = installed_models[0].name
            reasoning = f"Using available installed model '{first_installed}'."
            return ModelRecommendation(
                recommended_model=first_installed,
                reasoning=reasoning,
                is_installed=True,
            )

        # 2. Second priority: Recommend best model to download based on RAM tiers
        if available_ram_gb >= 32.0:
            target_profile = self.profiles[0]  # llama3:8b or 70b
        elif available_ram_gb >= 8.0:
            target_profile = self.profiles[0]  # llama3:8b
        else:
            target_profile = next(p for p in self.profiles if p.size_category == "small")  # phi3:mini

        reasoning = (
            f"No local models installed. Recommending pull for '{target_profile.name}' "
            f"tailored for {available_ram_gb:.1f}GB available RAM."
        )
        logger.warning(reasoning)

        return ModelRecommendation(
            recommended_model=target_profile.name,
            reasoning=reasoning,
            is_installed=False,
            min_ram_gb=target_profile.min_ram_gb,
        )
