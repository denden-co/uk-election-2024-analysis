# PhD Thesis Code

This directory contains PhD-level research code and models.

## Structure

```
phd_thesis/
└── models/
    ├── bert_model.py      # High-performance BERT model
    ├── ensemble.py        # Ensemble predictor system
    └── restore_system.py  # System restoration utilities
```

## Key Models

### BERT Model
- Fine-tuned BERTweet for political sentiment
- Optimized for social media text
- Domain-specific training

### Ensemble System
- Multi-model approach
- 80.3% F1 Score achieved
- Combines multiple prediction methods

## Usage

```bash
# Train BERT model
python -m src.phd_thesis.models.bert_model --train

# Run ensemble predictions
python -m src.phd_thesis.models.ensemble --predict
```

## Performance Metrics

- **Baseline**: 39.2% Accuracy
- **Enhanced**: 47.6% Accuracy  
- **Ensemble**: 85.2% Accuracy

## References

See thesis documentation for detailed methodology and results.
