#!/bin/bash
# Phase 2: File Organization Script

echo "Starting file organization..."

# 1. Move CampaignIQ Application Files
echo "Organizing CampaignIQ files..."
mv campaigniq_backend.py src/campaigniq/main.py 2>/dev/null
mv campaigniq_business_plan.py src/campaigniq/services/business_model.py 2>/dev/null
mv database_upgrade.py src/campaigniq/services/database.py 2>/dev/null
mv stripe_integration.py src/campaigniq/services/payment.py 2>/dev/null
mv anova_analytics_engine.py src/campaigniq/services/analytics_engine.py 2>/dev/null

# 2. Move Research - Sentiment Analysis
echo "Organizing sentiment analysis files..."
mv enhanced_party_sentiment_analysis.py src/research/sentiment_analysis/party_sentiment.py 2>/dev/null
mv advanced_sentiment_analytics.py src/research/sentiment_analysis/advanced_analytics.py 2>/dev/null
mv party_leader_sentiment_analysis.py src/research/sentiment_analysis/leader_sentiment.py 2>/dev/null

# 3. Move Research - Statistical Analysis
echo "Organizing statistical analysis files..."
mv uk_election_anova_analysis.py src/research/statistical_analysis/anova_analysis.py 2>/dev/null
mv proper_z_statistic_analysis.py src/research/statistical_analysis/z_statistic.py 2>/dev/null
mv z_score_ground_truth_validation.py src/research/statistical_analysis/validation.py 2>/dev/null

# 4. Move Research - Visualization
echo "Organizing visualization files..."
mv manifesto_engagement_visualization.py src/research/visualization/manifesto.py 2>/dev/null
mv display_anova_results.py src/research/visualization/anova_plots.py 2>/dev/null
mv digital_democracy_framework_analysis.py src/research/visualization/democracy_framework.py 2>/dev/null

# 5. Move Research - Validation
echo "Organizing validation files..."
mv data_validation_audit.py src/research/validation/data_audit.py 2>/dev/null
mv ground_truth_comparison.py src/research/validation/ground_truth.py 2>/dev/null
mv final_ground_truth_summary.py src/research/validation/truth_summary.py 2>/dev/null
mv kfold_cross_validation.py src/research/validation/cross_validation.py 2>/dev/null

# 6. Move Research - Analysis
echo "Organizing analysis files..."
mv leader_vs_agenda_comparative_analysis.py src/research/analysis/leader_agenda.py 2>/dev/null
mv final_comprehensive_report.py src/research/analysis/comprehensive_report.py 2>/dev/null
mv performance_comparison.py src/research/analysis/performance.py 2>/dev/null
mv performance_bottleneck_analysis.py src/research/analysis/bottlenecks.py 2>/dev/null

# 7. Move PhD Thesis Files
echo "Organizing PhD thesis files..."
mv high_performance_bert_single_model.py src/phd_thesis/models/bert_model.py 2>/dev/null
mv restore_high_performance_system.py src/phd_thesis/models/restore_system.py 2>/dev/null
mv restored_ensemble_predictor.py src/phd_thesis/models/ensemble.py 2>/dev/null

# 8. Move Pipeline Files
echo "Organizing pipeline files..."
mv electoral_intelligence_production_pipeline.py src/pipeline/production.py 2>/dev/null
mv electoral_iq_mvp_starter.py src/pipeline/mvp_starter.py 2>/dev/null

# 9. Archive old/duplicate versions
echo "Archiving old versions..."
mv corrected_sentiment_analysis.py archive/iterations/ 2>/dev/null
mv party_sentiment_analysis_fixed.py archive/iterations/ 2>/dev/null
mv party_leader_sentiment_comprehensive.py archive/iterations/ 2>/dev/null
mv party_sentiment_comprehensive_analysis.py archive/iterations/ 2>/dev/null
mv z_score_p_value_analysis.py archive/iterations/ 2>/dev/null
mv z_vs_t_statistic_comparison.py archive/iterations/ 2>/dev/null
mv improved_manifesto_visualization.py archive/iterations/ 2>/dev/null
mv quick_improvements.py archive/iterations/ 2>/dev/null
mv corrected_roc_auc_analysis.py archive/iterations/ 2>/dev/null
mv roc_auc_analysis.py archive/iterations/ 2>/dev/null
mv anova_layman_explanation.py archive/iterations/ 2>/dev/null
mv f_statistic_explanation.py archive/iterations/ 2>/dev/null
mv f_statistic_vs_p_value_clarification.py archive/iterations/ 2>/dev/null
mv technical_concepts_layman_guide.py archive/iterations/ 2>/dev/null
mv overfitting_prevention_guide.py archive/iterations/ 2>/dev/null
mv research_limitations_analysis.py archive/iterations/ 2>/dev/null
mv advanced_performance_improvement_roadmap.py archive/iterations/ 2>/dev/null

# 10. Archive deployment scripts
echo "Archiving old deployment files..."
mv deploy_campaigniq.py archive/old_deployments/ 2>/dev/null
mv deploy_production.py archive/old_deployments/ 2>/dev/null
mv "W 2-electoral_iq_mvp_starter.py" archive/old_deployments/ 2>/dev/null

echo "File organization complete!"
echo ""
echo "Summary:"
echo "- Core files moved to src/"
echo "- Old versions archived"
echo "- Ready for next steps"
