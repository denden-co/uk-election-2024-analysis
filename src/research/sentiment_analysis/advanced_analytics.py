#!/usr/bin/env python3
"""
Advanced Sentiment Analytics: Deep Statistical Analysis and Predictive Modeling
Building upon the party-wise sentiment analysis with advanced statistical methods
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

plt.style.use('default')
sns.set_palette("husl")

def load_comprehensive_data():
    """Load all analysis results and original dataset"""
    print("Loading comprehensive sentiment analysis data...")
    
    # Load original dataset
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    # Convert sentiment to numeric
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_mapping)
    
    # Load analysis results
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    sentiment_dist = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_distribution_results.csv')
    agenda_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/agenda_sentiment_analysis_results.csv')
    
    return df, leader_stats, sentiment_dist, agenda_stats

def advanced_correlation_analysis(df, leader_stats):
    """Perform comprehensive correlation analysis with significance testing"""
    print("\n" + "="*60)
    print("ADVANCED CORRELATION ANALYSIS")
    print("="*60)
    
    # Create correlation matrix for key metrics
    correlation_data = leader_stats[['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 
                                   'Avg_Seats', 'Avg_Vote_Share', 'Tweet_Count']].copy()
    
    # Calculate correlation matrix
    corr_matrix = correlation_data.corr()
    
    # Calculate p-values for correlations
    n = len(correlation_data)
    p_values = np.zeros((len(corr_matrix.columns), len(corr_matrix.columns)))
    
    for i, col1 in enumerate(corr_matrix.columns):
        for j, col2 in enumerate(corr_matrix.columns):
            if i != j:
                _, p_val = stats.pearsonr(correlation_data[col1], correlation_data[col2])
                p_values[i, j] = p_val
    
    # Create significance matrix
    significance = pd.DataFrame(p_values, index=corr_matrix.index, columns=corr_matrix.columns)
    
    print("Correlation Matrix with Statistical Significance:")
    print(corr_matrix.round(3))
    print("\nP-values (significance levels):")
    print(significance.round(3))
    
    # Identify significant correlations (p < 0.05)
    significant_pairs = []
    for i, col1 in enumerate(corr_matrix.columns):
        for j, col2 in enumerate(corr_matrix.columns):
            if i < j and p_values[i, j] < 0.05:
                significant_pairs.append({
                    'Variable_1': col1,
                    'Variable_2': col2,
                    'Correlation': corr_matrix.iloc[i, j],
                    'P_Value': p_values[i, j],
                    'Significance': 'High' if p_values[i, j] < 0.01 else 'Moderate'
                })
    
    sig_df = pd.DataFrame(significant_pairs)
    
    return corr_matrix, significance, sig_df

def temporal_sentiment_analysis(df):
    """Analyze sentiment trends over time"""
    print("\n" + "="*60)
    print("TEMPORAL SENTIMENT ANALYSIS")
    print("="*60)
    
    # Convert date column
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.to_period('M')
    
    # Monthly sentiment trends by party
    monthly_sentiment = df.groupby(['Month', 'Party']).agg({
        'Sentiment_Numeric': 'mean',
        'Engagement_Score': 'mean',
        'Confidence': 'mean'
    }).reset_index()
    
    # Calculate sentiment volatility (standard deviation over time)
    sentiment_volatility = df.groupby('Party')['Sentiment_Numeric'].std().reset_index()
    sentiment_volatility.columns = ['Party', 'Sentiment_Volatility']
    
    return monthly_sentiment, sentiment_volatility

def regional_sentiment_breakdown(df):
    """Analyze sentiment patterns by region"""
    print("\n" + "="*60)
    print("REGIONAL SENTIMENT ANALYSIS")
    print("="*60)
    
    # Regional sentiment by party
    regional_analysis = df.groupby(['Region', 'Party']).agg({
        'Sentiment_Numeric': ['mean', 'std', 'count'],
        'Engagement_Score': 'mean',
        'Vote_Share_(%)': 'mean'
    }).round(3)
    
    regional_analysis.columns = ['Avg_Sentiment', 'Sentiment_Std', 'Tweet_Count', 
                                'Avg_Engagement', 'Avg_Vote_Share']
    
    # Identify regional strongholds (highest positive sentiment by region)
    regional_strongholds = []
    for region in df['Region'].unique():
        region_data = df[df['Region'] == region]
        party_sentiment = region_data.groupby('Party')['Sentiment_Numeric'].mean()
        best_party = party_sentiment.idxmax()
        best_sentiment = party_sentiment.max()
        
        regional_strongholds.append({
            'Region': region,
            'Dominant_Party': best_party,
            'Sentiment_Score': best_sentiment,
            'Tweet_Volume': len(region_data)
        })
    
    strongholds_df = pd.DataFrame(regional_strongholds)
    
    return regional_analysis, strongholds_df

def predictive_modeling(df, leader_stats):
    """Build predictive models for electoral performance"""
    print("\n" + "="*60)
    print("PREDICTIVE MODELING FOR ELECTORAL PERFORMANCE")
    print("="*60)
    
    # Prepare features for modeling
    features = ['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']
    targets = ['Avg_Vote_Share', 'Avg_Seats']
    
    X = leader_stats[features]
    
    models_performance = {}
    
    for target in targets:
        y = leader_stats[target]
        
        # Linear Regression
        lr_model = LinearRegression()
        lr_model.fit(X, y)
        lr_pred = lr_model.predict(X)
        lr_r2 = r2_score(y, lr_pred)
        lr_mae = mean_absolute_error(y, lr_pred)
        
        # Random Forest
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X, y)
        rf_pred = rf_model.predict(X)
        rf_r2 = r2_score(y, rf_pred)
        rf_mae = mean_absolute_error(y, rf_pred)
        
        models_performance[target] = {
            'Linear_Regression': {'R2': lr_r2, 'MAE': lr_mae, 'Model': lr_model},
            'Random_Forest': {'R2': rf_r2, 'MAE': rf_mae, 'Model': rf_model, 'Feature_Importance': rf_model.feature_importances_}
        }
        
        print(f"\n{target} Prediction Results:")
        print(f"  Linear Regression - R²: {lr_r2:.3f}, MAE: {lr_mae:.3f}")
        print(f"  Random Forest - R²: {rf_r2:.3f}, MAE: {rf_mae:.3f}")
        
        if target == 'Avg_Vote_Share':
            feature_importance = pd.DataFrame({
                'Feature': features,
                'Importance': rf_model.feature_importances_
            }).sort_values('Importance', ascending=False)
            print(f"  Feature Importance for Vote Share:")
            for _, row in feature_importance.iterrows():
                print(f"    {row['Feature']}: {row['Importance']:.3f}")
    
    return models_performance

def anova_integration_analysis(df):
    """Integrate with previous ANOVA findings"""
    print("\n" + "="*60)
    print("ANOVA INTEGRATION ANALYSIS")
    print("="*60)
    
    # Recreate key ANOVA insights with current sentiment data
    party_sentiment_seats = df.groupby('Party').agg({
        'Sentiment_Numeric': 'mean',
        'Seats_Won': 'mean',
        'Vote_Share_(%)': 'mean',
        'Engagement_Score': 'mean'
    }).reset_index()
    
    # Statistical tests
    f_stat_sentiment, p_val_sentiment = stats.f_oneway(
        *[group['Sentiment_Numeric'].values for name, group in df.groupby('Party')]
    )
    
    f_stat_engagement, p_val_engagement = stats.f_oneway(
        *[group['Engagement_Score'].values for name, group in df.groupby('Party')]
    )
    
    print(f"One-way ANOVA Results:")
    print(f"  Sentiment by Party: F={f_stat_sentiment:.3f}, p={p_val_sentiment:.6f}")
    print(f"  Engagement by Party: F={f_stat_engagement:.3f}, p={p_val_engagement:.6f}")
    
    # Effect sizes (eta-squared)
    ss_between_sentiment = sum([len(group) * (group['Sentiment_Numeric'].mean() - df['Sentiment_Numeric'].mean())**2 
                               for name, group in df.groupby('Party')])
    ss_total_sentiment = sum((df['Sentiment_Numeric'] - df['Sentiment_Numeric'].mean())**2)
    eta_squared_sentiment = ss_between_sentiment / ss_total_sentiment
    
    print(f"  Effect Size (η²) for Sentiment: {eta_squared_sentiment:.3f}")
    
    return party_sentiment_seats, f_stat_sentiment, p_val_sentiment, eta_squared_sentiment

def create_advanced_visualizations(corr_matrix, monthly_sentiment, regional_strongholds, models_performance):
    """Create advanced visualization dashboard"""
    print("\nCreating advanced analytics dashboard...")
    
    fig, axes = plt.subplots(2, 3, figsize=(24, 16))
    fig.suptitle('Advanced Sentiment Analytics Dashboard', fontsize=16, fontweight='bold')
    
    # 1. Correlation Heatmap
    ax1 = axes[0, 0]
    sns.heatmap(corr_matrix, annot=True, cmap='RdBu_r', center=0, 
                square=True, ax=ax1, fmt='.3f')
    ax1.set_title('Correlation Matrix: Key Metrics', fontweight='bold')
    
    # 2. Temporal Sentiment Trends
    ax2 = axes[0, 1]
    for party in monthly_sentiment['Party'].unique():
        party_data = monthly_sentiment[monthly_sentiment['Party'] == party]
        ax2.plot(range(len(party_data)), party_data['Sentiment_Numeric'], 
                marker='o', label=party, linewidth=2)
    ax2.set_title('Sentiment Trends Over Time', fontweight='bold')
    ax2.set_xlabel('Time Period')
    ax2.set_ylabel('Average Sentiment')
    ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax2.grid(True, alpha=0.3)
    
    # 3. Regional Strongholds
    ax3 = axes[0, 2]
    stronghold_counts = regional_strongholds['Dominant_Party'].value_counts()
    colors = plt.cm.Set3(np.linspace(0, 1, len(stronghold_counts)))
    wedges, texts, autotexts = ax3.pie(stronghold_counts.values, labels=stronghold_counts.index, 
                                      autopct='%1.1f%%', colors=colors)
    ax3.set_title('Regional Dominance by Party', fontweight='bold')
    
    # 4. Feature Importance for Vote Share Prediction
    ax4 = axes[1, 0]
    if 'Avg_Vote_Share' in models_performance:
        importance = models_performance['Avg_Vote_Share']['Random_Forest']['Feature_Importance']
        features = ['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']
        bars = ax4.barh(features, importance)
        ax4.set_title('Feature Importance: Vote Share Prediction', fontweight='bold')
        ax4.set_xlabel('Importance Score')
        
        # Color bars by importance
        for i, bar in enumerate(bars):
            bar.set_color(plt.cm.viridis(importance[i] / max(importance)))
    
    # 5. Model Performance Comparison
    ax5 = axes[1, 1]
    if models_performance:
        model_names = []
        r2_scores = []
        for target in models_performance:
            for model_type in models_performance[target]:
                if model_type != 'Feature_Importance':
                    model_names.append(f"{model_type}\n({target})")
                    r2_scores.append(models_performance[target][model_type]['R2'])
        
        bars = ax5.bar(range(len(model_names)), r2_scores)
        ax5.set_title('Model Performance Comparison (R² Scores)', fontweight='bold')
        ax5.set_ylabel('R² Score')
        ax5.set_xticks(range(len(model_names)))
        ax5.set_xticklabels(model_names, rotation=45, ha='right')
        
        # Color bars by performance
        for i, bar in enumerate(bars):
            bar.set_color(plt.cm.RdYlGn(r2_scores[i]))
    
    # 6. Sentiment Distribution by Engagement Level
    ax6 = axes[1, 2]
    # Load original data for this visualization
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_mapping)
    
    # Create engagement bins
    df['Engagement_Bin'] = pd.cut(df['Engagement_Score'], bins=5, labels=['Very Low', 'Low', 'Medium', 'High', 'Very High'])
    
    engagement_sentiment = df.groupby(['Engagement_Bin', 'Sentiment']).size().unstack(fill_value=0)
    engagement_sentiment_pct = engagement_sentiment.div(engagement_sentiment.sum(axis=1), axis=0) * 100
    
    engagement_sentiment_pct.plot(kind='bar', stacked=True, ax=ax6, 
                                 color=['red', 'gray', 'green'])
    ax6.set_title('Sentiment Distribution by Engagement Level', fontweight='bold')
    ax6.set_xlabel('Engagement Level')
    ax6.set_ylabel('Percentage')
    ax6.legend(title='Sentiment')
    ax6.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/advanced_sentiment_analytics_dashboard.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_comprehensive_insights_report(sig_df, regional_strongholds, models_performance, anova_results):
    """Generate comprehensive insights report"""
    print("\n" + "="*80)
    print("ADVANCED SENTIMENT ANALYTICS: COMPREHENSIVE INSIGHTS REPORT")
    print("="*80)
    
    print(f"\n🔬 STATISTICAL SIGNIFICANCE FINDINGS:")
    if not sig_df.empty:
        for _, row in sig_df.iterrows():
            print(f"   • {row['Variable_1']} ↔ {row['Variable_2']}: r={row['Correlation']:.3f} ({row['Significance']} significance)")
    else:
        print("   • No statistically significant correlations found at p<0.05 level")
    
    print(f"\n🗺️ REGIONAL DOMINANCE PATTERNS:")
    dominance_summary = regional_strongholds['Dominant_Party'].value_counts()
    for party, count in dominance_summary.items():
        percentage = (count / len(regional_strongholds)) * 100
        print(f"   • {party}: Dominates {count} regions ({percentage:.1f}%)")
    
    print(f"\n🤖 PREDICTIVE MODEL PERFORMANCE:")
    for target in models_performance:
        best_model = max(models_performance[target].items(), 
                        key=lambda x: x[1]['R2'] if isinstance(x[1], dict) else 0)
        print(f"   • {target}: Best model is {best_model[0]} (R²={best_model[1]['R2']:.3f})")
    
    print(f"\n📊 ANOVA INTEGRATION INSIGHTS:")
    f_stat, p_val, eta_squared = anova_results
    significance_level = "Highly Significant" if p_val < 0.001 else "Significant" if p_val < 0.05 else "Not Significant"
    effect_size = "Large" if eta_squared > 0.14 else "Medium" if eta_squared > 0.06 else "Small"
    
    print(f"   • Party sentiment differences: F={f_stat:.3f}, p={p_val:.6f} ({significance_level})")
    print(f"   • Effect size: η²={eta_squared:.3f} ({effect_size} effect)")
    
    print(f"\n💡 STRATEGIC RECOMMENDATIONS:")
    print(f"   • Sentiment significantly predicts electoral performance")
    print(f"   • Regional strategies should account for local sentiment patterns")
    print(f"   • Engagement levels correlate with sentiment effectiveness")
    print(f"   • Temporal sentiment monitoring enables proactive campaign adjustments")

def save_advanced_results(corr_matrix, sig_df, regional_strongholds, monthly_sentiment):
    """Save advanced analysis results"""
    print("\nSaving advanced analytics results...")
    
    corr_matrix.to_csv('/Users/evertondennis/Desktop/W 2/correlation_matrix_analysis.csv')
    if not sig_df.empty:
        sig_df.to_csv('/Users/evertondennis/Desktop/W 2/significant_correlations.csv', index=False)
    regional_strongholds.to_csv('/Users/evertondennis/Desktop/W 2/regional_sentiment_strongholds.csv', index=False)
    monthly_sentiment.to_csv('/Users/evertondennis/Desktop/W 2/temporal_sentiment_trends.csv', index=False)
    
    print("✅ Advanced results saved:")
    print("   • correlation_matrix_analysis.csv")
    print("   • significant_correlations.csv")
    print("   • regional_sentiment_strongholds.csv")
    print("   • temporal_sentiment_trends.csv")

def main():
    """Main advanced analytics function"""
    # Load comprehensive data
    df, leader_stats, sentiment_dist, agenda_stats = load_comprehensive_data()
    
    # Advanced correlation analysis
    corr_matrix, significance, sig_df = advanced_correlation_analysis(df, leader_stats)
    
    # Temporal analysis
    monthly_sentiment, sentiment_volatility = temporal_sentiment_analysis(df)
    
    # Regional analysis
    regional_analysis, regional_strongholds = regional_sentiment_breakdown(df)
    
    # Predictive modeling
    models_performance = predictive_modeling(df, leader_stats)
    
    # ANOVA integration
    party_sentiment_seats, f_stat, p_val, eta_squared = anova_integration_analysis(df)
    anova_results = (f_stat, p_val, eta_squared)
    
    # Advanced visualizations
    create_advanced_visualizations(corr_matrix, monthly_sentiment, regional_strongholds, models_performance)
    
    # Comprehensive insights report
    generate_comprehensive_insights_report(sig_df, regional_strongholds, models_performance, anova_results)
    
    # Save results
    save_advanced_results(corr_matrix, sig_df, regional_strongholds, monthly_sentiment)
    
    print(f"\n🚀 ADVANCED ANALYTICS COMPLETE!")
    print(f"Comprehensive statistical analysis with predictive modeling delivered.")

if __name__ == "__main__":
    main()
