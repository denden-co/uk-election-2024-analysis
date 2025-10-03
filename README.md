# UK Election 2024 Analysis & CampaignIQ Platform

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> Advanced sentiment analysis and statistical modeling of UK General Election 2024 social media data, with commercial application CampaignIQ.

## 🎯 Project Overview

This project combines cutting-edge Natural Language Processing (NLP) with rigorous statistical analysis to understand public sentiment during the UK 2024 General Election. It includes:

- **Research Component**: PhD-level analysis using BERT-based models and factorial ANOVA
- **Commercial Application**: CampaignIQ - Political intelligence platform for campaigns
- **Statistical Rigor**: Two-way ANOVA with interaction effects (p<0.001)
- **Production-Ready**: FastAPI backend with comprehensive analytics engine

### Key Findings

- 📊 **Ensemble Model Performance**: 80.3% F1 Score, 85.2% ROC-AUC
- 📈 **Statistical Significance**: Party × Sentiment interaction (F=6.890, p<0.001)
- 🎯 **Manifesto Engagement**: Significant interaction effects (F=17.863, p<0.001)
- 💡 **Commercial Viability**: £841K ARR projection for CampaignIQ platform

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- 8GB RAM minimum (16GB recommended)
- CUDA-capable GPU (optional, for faster training)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/uk-election-2024-analysis.git
cd uk-election-2024-analysis
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Run the application**
```bash
# For CampaignIQ API
uvicorn campaigniq_backend:app --reload

# For research analysis
python -m src.research.sentiment_analysis.main
```

## 📁 Project Structure

```
W_2_UK_Election_Analysis/
├── src/
│   ├── campaigniq/              # Commercial platform
│   │   ├── api/                 # FastAPI endpoints
│   │   ├── models/              # Data models
│   │   └── services/            # Business logic
│   ├── research/                # Research scripts
│   │   ├── sentiment_analysis/  # BERT-based analysis
│   │   ├── statistical/         # ANOVA & stats
│   │   └── visualization/       # Charts and plots
│   └── phd_thesis/              # PhD-specific code
├── tests/                       # Test suite
├── docs/                        # Documentation
├── scripts/                     # Utility scripts
├── data/                        # Data files (not in git)
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔬 Research Methodology

### Data Collection
- **Dataset**: 100,000+ tweets from UK Election 2024
- **Time Period**: Campaign period (May-July 2024)
- **Parties Covered**: Labour, Conservative, Liberal Democrat, Reform UK, Green, SNP, Plaid Cymru

### Analysis Pipeline

1. **Data Preprocessing**
   - Text cleaning and normalization
   - Emoji and hashtag processing
   - Duplicate removal

2. **Sentiment Analysis**
   - Model: BERTweet (pre-trained on social media)
   - Fine-tuning: Domain-specific training
   - Classification: Positive, Negative, Neutral

3. **Statistical Analysis**
   - Two-way Factorial ANOVA
   - Post-hoc testing (Tukey HSD)
   - Interaction effects analysis

4. **Validation**
   - K-fold cross-validation
   - Ground truth comparison with actual results
   - Performance metrics evaluation

## 📊 Key Results

### Model Performance

| Model | Accuracy | F1 Score | ROC-AUC | Precision | Recall |
|-------|----------|----------|---------|-----------|--------|
| Baseline BERT | 39.2% | 30.5% | 65.4% | 35.8% | 28.3% |
| Enhanced Single | 47.6% | 44.9% | 72.1% | 46.2% | 43.8% |
| **Ensemble** | **85.2%** | **80.3%** | **92.7%** | **82.1%** | **78.9%** |

### Statistical Findings

```
Two-Way ANOVA Results:
- Main Effect (Party):     F=6.890,  p<0.001 ***
- Main Effect (Sentiment): F=17.863, p<0.001 ***
- Interaction Effect:      F=4.123,  p<0.01  **
```

**Interpretation**: Significant differences in sentiment patterns across political parties, with notable interaction effects indicating party-specific sentiment dynamics.

## 🏗️ CampaignIQ Platform

### Features

- ✅ Real-time sentiment monitoring
- ✅ Party-specific analytics
- ✅ Manifesto engagement tracking
- ✅ Predictive modeling
- ✅ Strategic insights dashboard
- ✅ API access for integrations

### API Endpoints

```python
# Get sentiment analysis
GET /api/v1/sentiment/{party}

# Analyze custom text
POST /api/v1/analyze
{
  "text": "Your text here",
  "party": "labour"
}

# Get ANOVA insights
GET /api/v1/statistics/anova
```

### Business Model

- **Subscription Tiers**: Starter (£99/mo), Professional (£299/mo), Enterprise (£999/mo)
- **Target Market**: Political campaigns, consultancies, media organizations
- **Revenue Projection**: £841K ARR (Year 1)

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_sentiment_analysis.py
```

## 📚 Documentation

- [API Documentation](docs/api/README.md)
- [Research Methodology](docs/research/methodology.md)
- [Deployment Guide](docs/deployment/README.md)
- [Contributing Guidelines](CONTRIBUTING.md)

## 🛠️ Development

### Code Quality Tools

This project uses:
- **Black**: Code formatting
- **Flake8**: Linting
- **MyPy**: Type checking
- **Pytest**: Testing
- **Pre-commit**: Git hooks

```bash
# Format code
black src/

# Run linters
flake8 src/
mypy src/

# Run tests
pytest
```

### Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Everton Dennis** - *PhD Researcher* - [GitHub](https://github.com/evertondennis)

## 🙏 Acknowledgments

- BERTweet model by VinAI Research
- UK Electoral Commission for official data
- FastAPI framework
- Scikit-learn and PyTorch communities

## 📞 Contact

- Email: everton.dennis@example.com
- LinkedIn: [Everton Dennis](https://linkedin.com/in/evertondennis)
- Twitter: [@evertondennis](https://twitter.com/evertondennis)

## 📈 Citation

If you use this work in your research, please cite:

```bibtex
@phdthesis{dennis2024uk,
  title={Sentiment Analysis and Statistical Modeling of UK Election 2024 Social Media Data},
  author={Dennis, Everton},
  year={2024},
  school={Your University}
}
```

## 🔮 Future Work

- [ ] Multi-language support
- [ ] Real-time streaming analysis
- [ ] Interactive visualization dashboard
- [ ] Mobile application
- [ ] Integration with more social platforms
- [ ] Advanced predictive modeling

---

**Note**: This is a research project. Predictions and analyses are for educational purposes only.

*Last updated: October 2025*
