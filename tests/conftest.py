"""
Pytest configuration and fixtures for ToonNova tests.
"""

import os
import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from apps.api.database import Base


@pytest.fixture
def temp_db():
    """Create a temporary SQLite database for testing."""
    # Create a temporary database file
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    # Create engine
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        yield session

    # Cleanup
    engine.dispose()
    os.unlink(db_path)


@pytest.fixture
def mock_settings(monkeypatch):
    """Provide mock settings for tests."""
    test_settings = {
        "APP_ENV": "development",
        "TEST_MODE": "true",
        "LLM_PROVIDER": "mock",
        "IMAGE_PROVIDER": "mock",
        "VIDEO_PROVIDER": "mock",
        "TTS_PROVIDER": "mock",
        "STORAGE_TYPE": "local",
        "MAX_DAILY_COST_USD": "0",
        "MAX_MONTHLY_COST_USD": "0",
        "REQUIRE_HUMAN_APPROVAL": "true",
        "PUBLISHING_ENABLED": "false",
    }
    for key, value in test_settings.items():
        monkeypatch.setenv(key, value)


@pytest.fixture
def test_output_dir(tmp_path):
    """Provide a temporary output directory for tests."""
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return output_dir
