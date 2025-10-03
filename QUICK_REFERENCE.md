# Quick Reference Guide - UK Election 2024 Analysis

## 🚀 Getting Started

### First Time Setup
```bash
# 1. Clone repository (if from GitHub)
git clone https://github.com/yourusername/uk-election-2024-analysis.git
cd uk-election-2024-analysis

# 2. Run setup script
./setup.sh

# 3. Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 4. Configure environment
cp .env.example .env
nano .env  # Edit with your settings
```

## 📝 Common Commands

### Development Workflow
```bash
# Activate virtual environment
source .venv/bin/activate

# Install/Update dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development tools

# Deactivate when done
deactivate
```

### Running the Application
```bash
# Start CampaignIQ API
uvicorn campaigniq_backend:app --reload

# Run research analysis
python -m src.research.sentiment_analysis.main

# Access API documentation
open http://localhost:8000/docs
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html

# Run specific test file
pytest tests/test_sentiment_analysis.py

# Run only fast tests (skip slow ones)
pytest -m "not slow"

# Run with verbose output
pytest -v
```

### Code Quality
```bash
# Format code with Black
black src/ tests/

# Sort imports
isort src/ tests/

# Run linter
flake8 src/ tests/

# Type checking
mypy src/

# Security check
bandit -r src/

# Run all quality checks
black src/ && isort src/ && flake8 src/ && mypy src/
```

### Pre-commit Hooks
```bash
# Install hooks
pre-commit install

# Run manually on all files
pre-commit run --all-files

# Run on specific files
pre-commit run --files src/module.py

# Update hooks to latest version
pre-commit autoupdate
```

## 🔧 Git Workflow

### Basic Workflow
```bash
# Check status
git status

# Stage changes
git add .                    # All files
git add file.py              # Specific file

# Commit with message
git commit -m "feat: add new feature"

# Push to remote
git push origin main

# Pull latest changes
git pull origin main
```

### Branch Workflow
```bash
# Create and switch to new branch
git checkout -b feature/new-feature

# Switch branches
git checkout main

# List branches
git branch

# Merge branch
git checkout main
git merge feature/new-feature

# Delete branch
git branch -d feature/new-feature
```

### Commit Message Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance

**Examples:**
```bash
git commit -m "feat(api): add sentiment analysis endpoint"
git commit -m "fix(model): correct BERT tokenization"
git commit -m "docs: update README with new examples"
```

## 🗂️ Project Structure Quick Reference

```
W 2/
├── src/                    # Source code (Phase 2)
├── tests/                  # Test files
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── conftest.py        # Pytest config
├── data/                  # Data files (not in git)
│   ├── raw/              # Original data
│   ├── processed/        # Cleaned data
│   └── results/          # Analysis results
├── models/                # Trained models (not in git)
├── logs/                  # Log files (not in git)
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── notebooks/             # Jupyter notebooks
```

## 📊 Key Files

| File | Purpose |
|------|---------|
| `README.md` | Project overview and documentation |
| `requirements.txt` | Production dependencies |
| `requirements-dev.txt` | Development dependencies |
| `pyproject.toml` | Python project configuration |
| `.env.example` | Environment variable template |
| `.gitignore` | Files to exclude from git |
| `setup.sh` | Automated setup script |
| `CONTRIBUTING.md` | Contribution guidelines |
| `CHANGELOG.md` | Version history |

## 🔍 Useful Snippets

### Load Environment Variables
```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("API_KEY")
```

### Run Tests in Python
```python
import pytest

# Run tests programmatically
pytest.main(["-v", "tests/"])
```

### Check Python Version
```bash
python --version
python3 --version
```

### Find Large Files
```bash
find . -type f -size +10M
```

### Clean Python Cache
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

## 🐛 Troubleshooting

### Virtual Environment Issues
```bash
# Remove and recreate virtual environment
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Dependency Conflicts
```bash
# Create fresh environment
python3 -m venv .venv_fresh
source .venv_fresh/bin/activate
pip install -r requirements.txt
```

### Git Issues
```bash
# Discard local changes
git restore file.py
git restore .

# Undo last commit (keep changes)
git reset --soft HEAD~1

# View commit history
git log --oneline
```

### Permission Errors
```bash
# Make script executable
chmod +x setup.sh
chmod +x scripts/*.sh
```

## 📚 Documentation Locations

- **API Docs**: http://localhost:8000/docs (when running)
- **Code Docs**: `docs/`
- **Research Docs**: See markdown files in root
- **Test Docs**: `tests/README.md`

## 🔗 Useful Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Black Code Style](https://black.readthedocs.io/)
- [Git Best Practices](https://git-scm.com/book/en/v2)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)

## 💡 Tips

1. **Always activate virtual environment** before working
2. **Run tests before committing** to catch issues early
3. **Use pre-commit hooks** to maintain code quality
4. **Write meaningful commit messages** for better history
5. **Keep .env file secure** - never commit it
6. **Update CHANGELOG.md** for significant changes
7. **Document as you code** - it's easier than later
8. **Use type hints** for better code clarity

## 🆘 Getting Help

```bash
# Python help
python --help
pip --help

# Git help
git --help
git <command> --help

# Pytest help
pytest --help

# Package help
python -c "import package; help(package)"
```

## 📞 Support

- **Issues**: Open a GitHub issue
- **Discussions**: Use GitHub Discussions
- **Email**: everton.dennis@example.com
- **Documentation**: See README.md

---

**Keep this guide handy for quick reference!**

*Last updated: October 2025*
