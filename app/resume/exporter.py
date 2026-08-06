"""Resume Exporter Module.

Handles serialization of ResumeProfile domain objects to formatted JSON strings or files,
and deserialization back into structured Pydantic models.
"""

import json
from pathlib import Path

from loguru import logger

from app.resume.models import ResumeProfile


class ResumeExporter:
    """Serializes and deserializes ResumeProfile models to/from JSON."""

    @staticmethod
    def to_json(profile: ResumeProfile, indent: int = 2) -> str:
        """Serialize ResumeProfile to formatted JSON string.

        Args:
            profile: Candidate ResumeProfile instance.
            indent: Indentation spaces for pretty printing.

        Returns:
            str: JSON formatted string.
        """
        return json.dumps(profile.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def export_to_file(cls, profile: ResumeProfile, output_path: str | Path) -> Path:
        """Write serialized ResumeProfile JSON to target file.

        Args:
            profile: Candidate ResumeProfile instance.
            output_path: Target JSON output path.

        Returns:
            Path: Written file path.
        """
        dest_path = Path(output_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        json_str = cls.to_json(profile)
        dest_path.write_text(json_str, encoding="utf-8")
        logger.success(f"Exported resume profile JSON to {dest_path}")
        return dest_path

    @staticmethod
    def from_json(json_str: str) -> ResumeProfile:
        """Deserialize JSON string into ResumeProfile domain model.

        Args:
            json_str: JSON formatted string.

        Returns:
            ResumeProfile: Parsed Pydantic model instance.
        """
        data = json.loads(json_str)
        return ResumeProfile.model_validate(data)

    @classmethod
    def from_json_file(cls, input_path: str | Path) -> ResumeProfile:
        """Load ResumeProfile from JSON file.

        Args:
            input_path: Path to JSON resume file.

        Returns:
            ResumeProfile: Parsed Pydantic model instance.
        """
        path = Path(input_path)
        json_str = path.read_text(encoding="utf-8")
        return cls.from_json(json_str)
