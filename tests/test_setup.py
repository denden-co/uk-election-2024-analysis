"""
Sample unit test file to demonstrate testing structure.
"""
import pytest


class TestProjectSetup:
    """Tests for basic project setup and configuration."""

    def test_python_version(self):
        """Test that Python version is 3.9 or higher."""
        import sys
        
        assert sys.version_info >= (3, 9), "Python 3.9+ required"

    def test_project_structure_exists(self, project_root_path):
        """Test that essential directories exist."""
        assert (project_root_path / "tests").exists()
        assert (project_root_path / "data").exists()
        assert (project_root_path / "logs").exists()
        assert (project_root_path / "models").exists()

    def test_configuration_files_exist(self, project_root_path):
        """Test that configuration files exist."""
        assert (project_root_path / "README.md").exists()
        assert (project_root_path / ".gitignore").exists()
        assert (project_root_path / "requirements.txt").exists()
        assert (project_root_path / "pyproject.toml").exists()


class TestSampleData:
    """Tests for sample data fixtures."""

    def test_sample_tweet_text_fixture(self, sample_tweet_text):
        """Test that sample tweet fixture is provided."""
        assert isinstance(sample_tweet_text, str)
        assert len(sample_tweet_text) > 0

    def test_sentiment_categories_fixture(self, sentiment_categories):
        """Test sentiment categories fixture."""
        assert len(sentiment_categories) == 3
        assert "positive" in sentiment_categories
        assert "negative" in sentiment_categories
        assert "neutral" in sentiment_categories

    def test_sample_parties_fixture(self, sample_parties):
        """Test parties fixture."""
        assert len(sample_parties) >= 5
        assert "labour" in sample_parties
        assert "conservative" in sample_parties


# Example test demonstrating parameterization
@pytest.mark.parametrize("text,expected_type", [
    ("Hello world", str),
    ("", str),
    ("This is a longer test string with multiple words", str),
])
def test_text_type_parameterized(text, expected_type):
    """Test that text is of expected type."""
    assert isinstance(text, expected_type)


# Example slow test that can be skipped
@pytest.mark.slow
def test_expensive_operation():
    """Example of a slow test that can be skipped with -m "not slow"."""
    import time
    time.sleep(0.1)  # Simulate slow operation
    assert True


# Example test that requires specific environment
@pytest.mark.skipif(
    not pytest.config.getoption("--run-integration"),
    reason="Integration tests not requested"
)
def test_integration_example():
    """Example integration test."""
    assert True
