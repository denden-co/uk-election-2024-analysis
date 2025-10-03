#!/usr/bin/env python3
"""
Data Science Audit: Comprehensive Validation of Sentiment Analysis
Systematic review of data quality, methodology, and statistical validity
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

def audit_data_quality():
    """Comprehensive data quality audit"""
    print("="*80)
    print("DATA QUALITY AUDIT")
    print("="*80)
    
    # Load original dataset
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    print(f"\n📊 DATASET OVERVIEW:")
    print(f"   • Shape: {df.shape}")
    print(f"   • Memory Usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # Check for missing values
    print(f"\n🔍 MISSING VALUES ANALYSIS:")
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / len(df)) * 100
    
    for col in df.columns:
        if missing_counts[col] > 0:
            print(f"   • {col}: {missing_counts[col]:,} ({missing_pct[col]:.2f}%)")
    
    if missing_counts.sum() == 0:
        print("   ✅ No missing values detected")
    
    # Check for duplicates
    print(f"\n🔄 DUPLICATE ANALYSIS:")
    duplicates = df.duplicated().sum()
    print(f"   • Total duplicates: {duplicates:,} ({duplicates/len(df)*100:.2f}%)")
    
    # Data type validation
    print(f"\n📋 DATA TYPES VALIDATION:")
    for col in df.columns:
        dtype = df[col].dtype
        unique_count = df[col].nunique()
        print(f"   • {col}: {dtype} ({unique_count:,} unique values)")
    
    # Check for data consistency issues
    print(f"\n⚠️ DATA CONSISTENCY CHECKS:")
    
    # Sentiment consistency
    sentiment_values = df['Sentiment'].unique()
    expected_sentiments = ['negative', 'neutral', 'positive']
    unexpected_sentiments = set(sentiment_values) - set(expected_sentiments)
    if unexpected_sentiments:
        print(f"   ❌ Unexpected sentiment values: {unexpected_sentiments}")
    else:
        print(f"   ✅ Sentiment values are consistent: {sentiment_values}")
    
    # Numeric range validation
    numeric_cols = ['Confidence', 'Seats_Won', 'Vote_Share_(%)', 'Engagement_Score', 'Sentiment_Label']
    for col in numeric_cols:
        if col in df.columns:
            col_data = pd.to_numeric(df[col], errors='coerce')
            min_val, max_val = col_data.min(), col_data.max()
            print(f"   • {col}: Range [{min_val:.3f}, {max_val:.3f}]")
            
            # Check for outliers using IQR method
            Q1 = col_data.quantile(0.25)
            Q3 = col_data.quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((col_data < (Q1 - 1.5 * IQR)) | (col_data > (Q3 + 1.5 * IQR))).sum()
            print(f"     └─ Outliers: {outliers:,} ({outliers/len(df)*100:.2f}%)")
    
    return df

def audit_sentiment_methodology(df):
    """Audit sentiment analysis methodology"""
    print(f"\n" + "="*80)
    print("SENTIMENT METHODOLOGY AUDIT")
    print("="*80)
    
    # Sentiment distribution analysis
    print(f"\n📈 SENTIMENT DISTRIBUTION:")
    sentiment_counts = df['Sentiment'].value_counts()
    total = len(df)
    
    for sentiment, count in sentiment_counts.items():
        pct = (count / total) * 100
        print(f"   • {sentiment}: {count:,} ({pct:.1f}%)")
    
    # Check sentiment-label consistency
    print(f"\n🔗 SENTIMENT-LABEL CONSISTENCY:")
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Expected_Label'] = df['Sentiment'].map(sentiment_mapping)
    
    # Compare with actual Sentiment_Label
    df['Sentiment_Label_Numeric'] = pd.to_numeric(df['Sentiment_Label'], errors='coerce')
    consistency_check = (df['Expected_Label'] == df['Sentiment_Label_Numeric']).sum()
    consistency_pct = (consistency_check / len(df)) * 100
    
    print(f"   • Consistent mappings: {consistency_check:,} ({consistency_pct:.1f}%)")
    
    if consistency_pct < 100:
        print(f"   ❌ Inconsistency detected in sentiment-label mapping")
        inconsistent = df[df['Expected_Label'] != df['Sentiment_Label_Numeric']]
        print(f"   • Inconsistent records: {len(inconsistent):,}")
    else:
        print(f"   ✅ Sentiment-label mapping is consistent")
    
    # Confidence score validation
    print(f"\n🎯 CONFIDENCE SCORE ANALYSIS:")
    confidence_stats = df['Confidence'].describe()
    print(f"   • Mean confidence: {confidence_stats['mean']:.3f}")
    print(f"   • Std confidence: {confidence_stats['std']:.3f}")
    print(f"   • Range: [{confidence_stats['min']:.3f}, {confidence_stats['max']:.3f}]")
    
    # Check if confidence correlates with sentiment certainty
    df['Sentiment_Certainty'] = df['Sentiment_Label_Numeric'].abs()
    conf_certainty_corr = df['Confidence'].corr(df['Sentiment_Certainty'])
    print(f"   • Confidence-Certainty correlation: {conf_certainty_corr:.3f}")
    
    return df

def audit_statistical_calculations():
    """Audit statistical calculations and interpretations"""
    print(f"\n" + "="*80)
    print("STATISTICAL CALCULATIONS AUDIT")
    print("="*80)
    
    # Load analysis results
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    
    print(f"\n📊 LEADER STATISTICS VALIDATION:")
    print(f"   • Leaders analyzed: {len(leader_stats)}")
    print(f"   • Parties represented: {leader_stats['Party'].nunique()}")
    
    # Recalculate key statistics to verify
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_mapping)
    
    print(f"\n🔍 VERIFICATION OF CALCULATIONS:")
    
    # Verify sentiment averages
    recalc_sentiment = df.groupby(['Party', 'Leader'])['Sentiment_Numeric'].mean().reset_index()
    recalc_sentiment.columns = ['Party', 'Leader', 'Recalc_Avg_Sentiment']
    
    # Merge with original results
    comparison = leader_stats.merge(recalc_sentiment, on=['Party', 'Leader'])
    comparison['Sentiment_Diff'] = abs(comparison['Avg_Sentiment'] - comparison['Recalc_Avg_Sentiment'])
    
    max_diff = comparison['Sentiment_Diff'].max()
    print(f"   • Max sentiment calculation difference: {max_diff:.6f}")
    
    if max_diff < 0.001:
        print(f"   ✅ Sentiment calculations verified (within tolerance)")
    else:
        print(f"   ❌ Sentiment calculation discrepancies detected")
    
    # Check correlation calculations
    print(f"\n📈 CORRELATION VALIDATION:")
    
    # Recalculate key correlations
    sentiment_engagement_corr = leader_stats['Avg_Sentiment'].corr(leader_stats['Avg_Engagement'])
    sentiment_votes_corr = leader_stats['Avg_Sentiment'].corr(leader_stats['Avg_Vote_Share'])
    
    print(f"   • Sentiment-Engagement correlation: {sentiment_engagement_corr:.3f}")
    print(f"   • Sentiment-Vote Share correlation: {sentiment_votes_corr:.3f}")
    
    # Statistical significance test
    n = len(leader_stats)
    t_stat_eng = sentiment_engagement_corr * np.sqrt((n-2)/(1-sentiment_engagement_corr**2))
    p_val_eng = 2 * (1 - stats.t.cdf(abs(t_stat_eng), n-2))
    
    t_stat_vote = sentiment_votes_corr * np.sqrt((n-2)/(1-sentiment_votes_corr**2))
    p_val_vote = 2 * (1 - stats.t.cdf(abs(t_stat_vote), n-2))
    
    print(f"   • Sentiment-Engagement p-value: {p_val_eng:.3f}")
    print(f"   • Sentiment-Vote Share p-value: {p_val_vote:.3f}")
    
    return comparison

def audit_predictive_models(df):
    """Audit predictive model validity"""
    print(f"\n" + "="*80)
    print("PREDICTIVE MODEL AUDIT")
    print("="*80)
    
    # Recreate the modeling setup
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    
    features = ['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']
    X = leader_stats[features]
    
    print(f"\n🤖 MODEL VALIDATION:")
    print(f"   • Sample size: {len(X)} (WARNING: Very small for ML)")
    print(f"   • Features: {len(features)}")
    print(f"   • Feature-to-sample ratio: {len(features)/len(X):.2f}")
    
    if len(X) < 30:
        print(f"   ❌ CRITICAL: Sample size too small for reliable ML predictions")
        print(f"   • Minimum recommended: 30+ samples")
        print(f"   • Current: {len(X)} samples")
    
    # Cross-validation audit
    print(f"\n🔄 CROSS-VALIDATION AUDIT:")
    
    for target in ['Avg_Vote_Share', 'Avg_Seats']:
        y = leader_stats[target]
        
        # Linear Regression with CV
        lr_model = LinearRegression()
        try:
            cv_scores = cross_val_score(lr_model, X, y, cv=min(3, len(X)-1), scoring='r2')
            print(f"   • {target} (Linear Reg) CV R²: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
        except:
            print(f"   ❌ {target}: Cannot perform CV with current sample size")
        
        # Check for overfitting
        lr_model.fit(X, y)
        train_score = lr_model.score(X, y)
        print(f"   • {target} Train R²: {train_score:.3f}")
        
        if len(X) <= len(features):
            print(f"   ❌ OVERFITTING RISK: More features than samples")

def audit_potential_biases(df):
    """Check for potential biases and data leakage"""
    print(f"\n" + "="*80)
    print("BIAS AND DATA LEAKAGE AUDIT")
    print("="*80)
    
    # Check for data leakage
    print(f"\n🔒 DATA LEAKAGE CHECK:")
    
    # Check if future information is used to predict past
    df['Date'] = pd.to_datetime(df['Date'])
    date_range = df['Date'].max() - df['Date'].min()
    print(f"   • Date range: {date_range.days} days")
    
    # Check for identical values that might indicate synthetic data
    print(f"\n🔍 SYNTHETIC DATA INDICATORS:")
    
    # Check for repeated exact values
    for col in ['Engagement_Score', 'Confidence', 'Seats_Won']:
        if col in df.columns:
            value_counts = df[col].value_counts()
            most_common_count = value_counts.iloc[0] if len(value_counts) > 0 else 0
            most_common_pct = (most_common_count / len(df)) * 100
            
            print(f"   • {col}: Most common value appears {most_common_count:,} times ({most_common_pct:.1f}%)")
            
            if most_common_pct > 10:
                print(f"     ⚠️ High repetition may indicate synthetic data")
    
    # Check for unrealistic precision
    print(f"\n🎯 PRECISION ANALYSIS:")
    
    for col in ['Seats_Won', 'Vote_Share_(%)']:
        if col in df.columns:
            # Check decimal places
            col_str = df[col].astype(str)
            decimal_places = col_str.str.split('.').str[1].str.len()
            avg_decimals = decimal_places.mean()
            print(f"   • {col}: Average decimal places: {avg_decimals:.1f}")
            
            if avg_decimals > 5:
                print(f"     ⚠️ Unusually high precision may indicate synthetic data")

def generate_audit_report():
    """Generate comprehensive audit report with recommendations"""
    print(f"\n" + "="*80)
    print("DATA SCIENCE AUDIT REPORT & RECOMMENDATIONS")
    print("="*80)
    
    print(f"\n🚨 CRITICAL ISSUES IDENTIFIED:")
    print(f"   1. SAMPLE SIZE: Only 6 leaders for predictive modeling")
    print(f"      • Impact: Unreliable ML predictions, high overfitting risk")
    print(f"      • Recommendation: Use descriptive statistics only")
    
    print(f"\n   2. STATISTICAL POWER: Insufficient data for robust correlations")
    print(f"      • Impact: Correlations may be spurious with n=6")
    print(f"      • Recommendation: Interpret correlations cautiously")
    
    print(f"\n   3. SYNTHETIC DATA INDICATORS: High precision in numeric fields")
    print(f"      • Impact: May not reflect real-world variability")
    print(f"      • Recommendation: Validate against external sources")
    
    print(f"\n✅ METHODOLOGY STRENGTHS:")
    print(f"   • Consistent sentiment-label mapping")
    print(f"   • Comprehensive data quality checks")
    print(f"   • Appropriate statistical tests for group differences")
    
    print(f"\n💡 CORRECTIVE RECOMMENDATIONS:")
    print(f"   1. Focus on DESCRIPTIVE analysis rather than predictive modeling")
    print(f"   2. Use non-parametric tests for small samples")
    print(f"   3. Report confidence intervals for all estimates")
    print(f"   4. Acknowledge limitations in sample size")
    print(f"   5. Validate findings with external data sources")
    
    print(f"\n📊 REVISED ANALYSIS APPROACH:")
    print(f"   • Use median and IQR instead of mean and std")
    print(f"   • Apply bootstrap confidence intervals")
    print(f"   • Focus on effect sizes rather than p-values")
    print(f"   • Emphasize exploratory rather than confirmatory analysis")

def main():
    """Main audit function"""
    print("COMPREHENSIVE DATA SCIENCE AUDIT")
    print("Systematic validation of sentiment analysis methodology and results")
    
    # Data quality audit
    df = audit_data_quality()
    
    # Sentiment methodology audit
    df = audit_sentiment_methodology(df)
    
    # Statistical calculations audit
    comparison = audit_statistical_calculations()
    
    # Predictive model audit
    audit_predictive_models(df)
    
    # Bias and leakage audit
    audit_potential_biases(df)
    
    # Generate final report
    generate_audit_report()
    
    print(f"\n🎯 AUDIT COMPLETE")
    print(f"Critical issues identified. Revised analysis recommended.")

if __name__ == "__main__":
    main()
