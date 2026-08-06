"""Pytest configuration and shared test fixtures."""

import asyncio
from pathlib import Path
import pytest
import pytest_asyncio

from app.config.settings import Settings, get_settings
from app.database.database import DatabaseManager, get_db_manager
from app.database.session import get_async_session_factory
from app.resume.models import ContactInfo, ResumeProfile


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Fixture providing settings instance."""
    return get_settings()


@pytest_asyncio.fixture(scope="function")
async def test_db_session(test_settings: Settings):
    """Fixture providing initialized async database session."""
    db_manager = get_db_manager(test_settings)
    await db_manager.init_schema()

    session_factory = get_async_session_factory(test_settings)
    async with session_factory() as session:
        yield session


@pytest.fixture
def sample_candidate_profile() -> ResumeProfile:
    """Fixture providing a standard candidate ResumeProfile."""
    return ResumeProfile(
        contact_info=ContactInfo(
            full_name="Jane Doe",
            email="jane.doe@example.com",
            phone="+1 555-0199",
            location="San Francisco, CA",
        ),
        summary="Senior Software & Cloud DevOps Engineer with 6+ years experience in Python, AWS, Docker, and Kubernetes.",
        skills=["Python", "AWS", "Docker", "Kubernetes", "FastAPI", "PostgreSQL", "CI/CD"],
        raw_text="Jane Doe. Senior Cloud DevOps Engineer. Python, AWS, Docker, Kubernetes, FastAPI.",
    )
