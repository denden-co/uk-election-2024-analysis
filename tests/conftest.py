"""
Pytest configuration file for UK Election 2024 Analysis project.
"""
import os
import sys
from pathlib import Path

import pytest

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


@pytest.fixture(scope="session")
def project_root_path() -> Path:
    """Return the project root directory path."""
    # Go up from tests directory to project root
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def data_dir(project_root_path: Path) -> Path:
    """Return the data directory path."""
    return project_root_path / "data"


@pytest.fixture(scope="session")
def test_data_dir(project_root_path: Path) -> Path:
    """Return the test data directory path."""
    return project_root_path / "tests" / "fixtures"


@pytest.fixture
def sample_tweet_text() -> str:
    """Return sample tweet text for testing."""
    return "This is a great policy that will help working families!"


@pytest.fixture
def sample_negative_tweet() -> str:
    """Return sample negative tweet for testing."""
    return "This policy is terrible and will hurt the economy."


@pytest.fixture
def sample_neutral_tweet() -> str:
    """Return sample neutral tweet for testing."""
    return "The government announced a new policy today."


@pytest.fixture
def mock_environment_variables(monkeypatch):
    """Set up mock environment variables for testing."""
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "True")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-not-for-production")
    

@pytest.fixture
def sample_parties() -> list:
    """Return list of UK political parties."""
    return [
        "labour",
        "conservative",
        "liberal_democrat",
        "reform_uk",
        "green",
        "snp",
        "plaid_cymru",
    ]


@pytest.fixture
def sentiment_categories() -> list:
    """Return sentiment categories."""
    return ["positive", "negative", "neutral"]
