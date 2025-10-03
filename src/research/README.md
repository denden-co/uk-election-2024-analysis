# Research Code

This directory contains all research analysis code for the UK Election 2024 project.

## Structure

```
research/
├── sentiment_analysis/        # Sentiment analysis models
│   ├── party_sentiment.py    # Party-level sentiment analysis
│   ├── leader_sentiment.py   # Leader-specific analysis
│   └── advanced_analytics.py # Advanced sentiment analytics
│
├── statistical_analysis/      # Statistical methods
│   ├── anova_analysis.py     # Two-way ANOVA implementation
│   ├── z_statistic.py        # Z-statistic analysis
│   └── validation.py         # Ground truth validation
│
├── visualization/             # Data visualization
│   ├── manifesto.py          # Manifesto engagement plots
│   ├── anova_plots.py        # ANOVA visualizations
│   └── democracy_framework.py # Democracy framework analysis
│
├── validation/                # Model validation
│   ├── data_audit.py         # Data quality checks
│   ├── ground_truth.py       # Ground truth comparison
│   ├── truth_summary.py      # Validation summary
│   └── cross_validation.py   # K-fold cross-validation
│
└── analysis/                  # General analysis
    ├── leader_agenda.py      # Leader vs agenda comparison
    ├── comprehensive_report.py # Full analysis report
    ├── performance.py        # Performance metrics
    └── bottlenecks.py        # Performance bottleneck analysis
```

## Key Results

- **Ensemble Model**: 80.3% F1 Score, 85.2% ROC-AUC
- **ANOVA**: Significant Party × Sentiment interaction (F=6.890, p<0.001)
- **Validation**: Ground truth comparison confirms model accuracy

## Running Analysis

```bash
# Sentiment analysis
python -m src.research.sentiment_analysis.party_sentiment

# Statistical analysis
python -m src.research.statistical_analysis.anova_analysis

# Generate visualizations
python -m src.research.visualization.manifesto
```

## Dependencies

See `requirements.txt` for all dependencies. Key packages:
- transformers (BERT models)
- scikit-learn (ML)
- statsmodels (ANOVA)
- matplotlib/seaborn (visualization)
