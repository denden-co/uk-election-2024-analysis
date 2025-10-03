#!/bin/bash
# Setup script for UK Election 2024 Analysis & CampaignIQ
# Run this script after cloning the repository

set -e  # Exit on error

echo "=================================================="
echo "UK Election 2024 Analysis - Setup Script"
echo "=================================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

required_version="3.9"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo -e "${RED}Error: Python 3.9 or higher is required${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python version OK${NC}"
echo ""

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo "Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source .venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
python -m pip install --upgrade pip
echo -e "${GREEN}✓ pip upgraded${NC}"
echo ""

# Install dependencies
echo -e "${YELLOW}Installing production dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ Production dependencies installed${NC}"
echo ""

# Ask if user wants to install development dependencies
read -p "Install development dependencies (testing, linting, etc.)? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Installing development dependencies...${NC}"
    pip install -r requirements-dev.txt
    echo -e "${GREEN}✓ Development dependencies installed${NC}"
    echo ""
fi

# Create necessary directories
echo -e "${YELLOW}Creating project directories...${NC}"
mkdir -p data/raw data/processed data/results
mkdir -p logs
mkdir -p models
mkdir -p tests
echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠ Please edit .env file with your configuration${NC}"
else
    echo ".env file already exists"
fi
echo ""

# Download NLTK data (if needed)
echo -e "${YELLOW}Checking NLTK data...${NC}"
python -c "
import nltk
try:
    nltk.data.find('tokenizers/punkt')
    print('NLTK data already downloaded')
except LookupError:
    print('Downloading NLTK data...')
    nltk.download('punkt')
    nltk.download('stopwords')
    print('✓ NLTK data downloaded')
" 2>/dev/null || echo "NLTK not required for this project"
echo ""

# Install pre-commit hooks if dev dependencies are installed
if [ -f "requirements-dev.txt" ] && pip list | grep -q "pre-commit"; then
    read -p "Install pre-commit hooks? [y/N] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Installing pre-commit hooks...${NC}"
        pre-commit install
        echo -e "${GREEN}✓ Pre-commit hooks installed${NC}"
        echo ""
    fi
fi

# Run tests to verify installation (if pytest is available)
if pip list | grep -q "pytest"; then
    read -p "Run tests to verify installation? [y/N] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Running tests...${NC}"
        pytest tests/ -v || echo -e "${YELLOW}Some tests failed. This might be expected if data is not yet available.${NC}"
        echo ""
    fi
fi

# Summary
echo "=================================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source .venv/bin/activate"
echo ""
echo "2. Edit .env file with your configuration:"
echo "   nano .env"
echo ""
echo "3. Place your data files in:"
echo "   data/raw/UK_Election_100K_Expanded.csv"
echo ""
echo "4. Run the CampaignIQ backend:"
echo "   uvicorn campaigniq_backend:app --reload"
echo ""
echo "5. Run research analysis:"
echo "   python -m src.research.sentiment_analysis.main"
echo ""
echo "6. Run tests:"
echo "   pytest"
echo ""
echo "For more information, see README.md"
echo ""
echo -e "${GREEN}Happy analyzing! 🚀${NC}"
