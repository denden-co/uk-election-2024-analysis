# Phase 2: Code Organization Plan

## File Organization Strategy

### 1. CampaignIQ Application Files → src/campaigniq/
**Main Backend:**
- campaigniq_backend.py → src/campaigniq/main.py

**Business Logic:**
- campaigniq_business_plan.py → src/campaigniq/services/business_model.py
- stripe_integration.py → src/campaigniq/services/payment.py

**Database & Deployment:**
- database_upgrade.py → src/campaigniq/services/database.py
- deploy_campaigniq.py → scripts/deploy_campaigniq.sh (convert to script)
- deploy_production.py → scripts/deploy_production.sh

### 2. Research/Analysis Files → src/research/
**Sentiment Analysis:**
- enhanced_party_sentiment_analysis.py → src/research/sentiment_analysis/party_sentiment.py
- advanced_sentiment_analytics.py → src/research/sentiment_analysis/advanced_analytics.py
- corrected_sentiment_analysis.py → archive/iterations/ (old version)
- party_sentiment_analysis_fixed.py → archive/iterations/ (old version)
- party_leader_sentiment_analysis.py → src/research/sentiment_analysis/leader_sentiment.py
- party_leader_sentiment_comprehensive.py → archive/iterations/ (old version)
- party_sentiment_comprehensive_analysis.py → archive/iterations/ (duplicate)

**Statistical Analysis:**
- anova_analytics_engine.py → src/research/statistical_analysis/anova_engine.py
- uk_election_anova_analysis.py → src/research/statistical_analysis/anova_analysis.py
- anova_layman_explanation.py → docs/research/anova_explanation.md (convert)
- f_statistic_explanation.py → docs/research/f_statistic.md (convert)
- f_statistic_vs_p_value_clarification.py → docs/research/ (convert)
- proper_z_statistic_analysis.py → src/research/statistical_analysis/z_statistic.py
- z_score_ground_truth_validation.py → src/research/statistical_analysis/validation.py
- z_score_p_value_analysis.py → archive/iterations/ (old version)
- z_vs_t_statistic_comparison.py → archive/iterations/ (reference)

**Visualization:**
- manifesto_engagement_visualization.py → src/research/visualization/manifesto.py
- improved_manifesto_visualization.py → archive/iterations/ (old version)
- display_anova_results.py → src/research/visualization/anova_plots.py
- digital_democracy_framework_analysis.py → src/research/visualization/democracy_framework.py

**Validation & Analysis:**
- data_validation_audit.py → src/research/validation/data_audit.py
- ground_truth_comparison.py → src/research/validation/ground_truth.py
- final_ground_truth_summary.py → src/research/validation/truth_summary.py
- kfold_cross_validation.py → src/research/validation/cross_validation.py
- leader_vs_agenda_comparative_analysis.py → src/research/analysis/leader_agenda.py
- final_comprehensive_report.py → src/research/analysis/comprehensive_report.py

**Performance & Optimization:**
- performance_comparison.py → src/research/analysis/performance.py
- performance_bottleneck_analysis.py → src/research/analysis/bottlenecks.py
- advanced_performance_improvement_roadmap.py → docs/research/performance_roadmap.md

### 3. PhD Thesis Code → src/phd_thesis/
- high_performance_bert_single_model.py → src/phd_thesis/models/bert_model.py
- restore_high_performance_system.py → src/phd_thesis/models/restore_system.py
- restored_ensemble_predictor.py → src/phd_thesis/models/ensemble.py
- research_limitations_analysis.py → docs/research/limitations.md

### 4. Utility & Quick Fixes → archive/iterations/
- quick_improvements.py
- corrected_roc_auc_analysis.py (if newer version exists)
- roc_auc_analysis.py
- overfitting_prevention_guide.py → docs/research/overfitting.md

### 5. Production Pipeline → src/
- electoral_intelligence_production_pipeline.py → src/pipeline/production.py
- electoral_iq_mvp_starter.py → src/pipeline/mvp_starter.py

### 6. Technical Documentation → docs/research/
- technical_concepts_layman_guide.py → docs/research/technical_concepts.md

## Actions to Take

1. Create all necessary directories
2. Move core application files first (CampaignIQ)
3. Organize research files by category
4. Archive old/duplicate versions
5. Create __init__.py files for all packages
6. Update imports in moved files
7. Add README.md to each major directory
8. Test that imports still work
9. Commit organized structure

## Priority Order

1. CampaignIQ backend (main application)
2. Core research algorithms
3. Statistical analysis
4. Visualization tools
5. Archive old versions
6. Documentation conversion
