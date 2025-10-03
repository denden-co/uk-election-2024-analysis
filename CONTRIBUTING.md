# Contributing to UK Election 2024 Analysis

Thank you for your interest in contributing to this project! This document provides guidelines and instructions for contributing.

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please be respectful and constructive in your interactions.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce** the behavior
- **Expected behavior**
- **Actual behavior**
- **Screenshots** if applicable
- **Environment details** (OS, Python version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case** - why would this be useful?
- **Possible implementation** - if you have ideas

### Pull Requests

1. Fork the repository
2. Create a new branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/uk-election-2024-analysis.git
   cd uk-election-2024-analysis
   ```

2. **Run setup script**
   ```bash
   ./setup.sh
   ```

3. **Activate virtual environment**
   ```bash
   source .venv/bin/activate
   ```

4. **Install development dependencies**
   ```bash
   pip install -r requirements-dev.txt
   ```

## Coding Standards

### Python Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with some modifications:

- **Line length**: 88 characters (Black default)
- **Imports**: Sorted using isort
- **Type hints**: Required for all functions
- **Docstrings**: Google style for all public functions/classes

### Code Quality Tools

Before submitting a PR, ensure your code passes all checks:

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Run linters
flake8 src/ tests/
pylint src/

# Type checking
mypy src/

# Run tests
pytest

# Check security
bandit -r src/
safety check
```

### Pre-commit Hooks

We use pre-commit hooks to ensure code quality:

```bash
# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Testing Guidelines

### Writing Tests

- Write tests for all new features
- Maintain or improve code coverage (target: 80%+)
- Use descriptive test names
- Follow the Arrange-Act-Assert pattern

```python
def test_sentiment_analysis_returns_correct_categories():
    # Arrange
    text = "I love this policy!"
    analyzer = SentimentAnalyzer()
    
    # Act
    result = analyzer.analyze(text)
    
    # Assert
    assert result.category in ["positive", "negative", "neutral"]
    assert 0 <= result.confidence <= 1
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_sentiment_analysis.py

# Run with coverage
pytest --cov=src --cov-report=html

# Run only fast tests
pytest -m "not slow"
```

## Documentation

### Code Documentation

- All public functions/classes must have docstrings
- Use Google-style docstrings
- Include examples where helpful

```python
def analyze_sentiment(text: str, model: str = "bertweet") -> SentimentResult:
    """Analyze sentiment of given text.
    
    Args:
        text: Input text to analyze
        model: Model to use for analysis (default: "bertweet")
        
    Returns:
        SentimentResult containing category and confidence score
        
    Raises:
        ValueError: If text is empty or model is unsupported
        
    Example:
        >>> result = analyze_sentiment("Great policy!")
        >>> print(result.category)
        'positive'
    """
    ...
```

### Documentation Updates

- Update README.md for user-facing changes
- Update API documentation for endpoint changes
- Add entries to CHANGELOG.md

## Commit Messages

Write clear, descriptive commit messages:

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```
feat(sentiment): add support for multilingual analysis

Implement multilingual sentiment analysis using mBERT model.
Supports English, Spanish, French, and German.

Closes #123
```

```
fix(api): correct response format for /analyze endpoint

Previously returned nested dict, now returns flat structure
for consistency with other endpoints.

Fixes #456
```

## Project Structure

```
src/
├── campaigniq/          # Main application
│   ├── api/            # API endpoints
│   ├── models/         # Data models
│   ├── services/       # Business logic
│   └── utils/          # Utilities
├── research/           # Research code
└── phd_thesis/         # PhD-specific code

tests/
├── unit/              # Unit tests
├── integration/       # Integration tests
└── conftest.py        # Pytest configuration
```

## Review Process

1. **Automated Checks**: CI/CD pipeline runs tests and linting
2. **Code Review**: At least one maintainer reviews the code
3. **Testing**: Verify all tests pass
4. **Documentation**: Check that documentation is updated
5. **Merge**: Once approved, PR will be merged

## Questions?

If you have questions:

1. Check the [README.md](README.md)
2. Search [existing issues](https://github.com/yourusername/uk-election-2024-analysis/issues)
3. Open a new issue with your question

## Recognition

Contributors will be recognized in:

- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing! 🎉
