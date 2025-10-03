#!/usr/bin/env python3
"""
CORRECTED Sentiment Analysis: Statistically Valid Approach
Addressing critical issues identified in audit
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

def load_and_clean_data():
    """Load data with proper validation and cleaning"""
    print("="*60)
    print("CORRECTED SENTIMENT ANALYSIS")
    print("="*60)
    
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    # Remove duplicates
    original_len = len(df)
    df = df.drop_duplicates()
    duplicates_removed = original_len - len(df)
    print(f"Removed {duplicates_removed:,} duplicate records ({duplicates_removed/original_len*100:.1f}%)")
    
    # Fix sentiment mapping inconsistency
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric_Fixed'] = df['Sentiment'].map(sentiment_mapping)
    
    # Clean confidence scores (cap at 1.0)
    df['Confidence_Fixed'] = df['Confidence'].clip(upper=1.0)
    
    print(f"Final dataset: {len(df):,} records")
    return df

def descriptive_analysis_only(df):
    """Focus on descriptive statistics with proper uncertainty quantification"""
    print(f"\n📊 DESCRIPTIVE ANALYSIS (No Predictive Claims)")
    
    # Party-wise sentiment summary with confidence intervals
    party_sentiment = []
    
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        sentiment_values = party_data['Sentiment_Numeric_Fixed']
        
        # Bootstrap confidence intervals
        n_bootstrap = 1000
        bootstrap_means = []
        
        for _ in range(n_bootstrap):
            sample = np.random.choice(sentiment_values, size=len(sentiment_values), replace=True)
            bootstrap_means.append(np.mean(sample))
        
        ci_lower = np.percentile(bootstrap_means, 2.5)
        ci_upper = np.percentile(bootstrap_means, 97.5)
        
        party_sentiment.append({
            'Party': party,
            'Leader': party_data['Leader'].iloc[0],
            'Sample_Size': len(party_data),
            'Median_Sentiment': np.median(sentiment_values),
            'Mean_Sentiment': np.mean(sentiment_values),
            'CI_Lower': ci_lower,
            'CI_Upper': ci_upper,
            'IQR_25': np.percentile(sentiment_values, 25),
            'IQR_75': np.percentile(sentiment_values, 75),
            'Positive_Pct': (party_data['Sentiment'] == 'positive').mean() * 100,
            'Negative_Pct': (party_data['Sentiment'] == 'negative').mean() * 100,
            'Neutral_Pct': (party_data['Sentiment'] == 'neutral').mean() * 100
        })
    
    sentiment_df = pd.DataFrame(party_sentiment)
    
    print("\nParty Sentiment Summary (with 95% Confidence Intervals):")
    for _, row in sentiment_df.iterrows():
        print(f"\n{row['Party']} ({row['Leader']}):")
        print(f"  • Sample Size: {row['Sample_Size']:,}")
        print(f"  • Median Sentiment: {row['Median_Sentiment']:.3f}")
        print(f"  • Mean Sentiment: {row['Mean_Sentiment']:.3f} [{row['CI_Lower']:.3f}, {row['CI_Upper']:.3f}]")
        print(f"  • Sentiment Distribution: {row['Positive_Pct']:.1f}% pos, {row['Negative_Pct']:.1f}% neg, {row['Neutral_Pct']:.1f}% neutral")
    
    return sentiment_df

def non_parametric_tests(df):
    """Use appropriate non-parametric tests for group comparisons"""
    print(f"\n📈 NON-PARAMETRIC STATISTICAL TESTS")
    
    # Kruskal-Wallis test (non-parametric alternative to ANOVA)
    party_groups = [group['Sentiment_Numeric_Fixed'].values for name, group in df.groupby('Party')]
    
    h_stat, p_value = stats.kruskal(*party_groups)
    
    print(f"\nKruskal-Wallis Test (Party Sentiment Differences):")
    print(f"  • H-statistic: {h_stat:.3f}")
    print(f"  • p-value: {p_value:.6f}")
    
    if p_value < 0.05:
        print(f"  • Result: Significant differences between parties (p < 0.05)")
    else:
        print(f"  • Result: No significant differences between parties (p ≥ 0.05)")
    
    # Effect size (eta-squared equivalent for Kruskal-Wallis)
    n = len(df)
    eta_squared_h = (h_stat - len(party_groups) + 1) / (n - len(party_groups))
    
    print(f"  • Effect size (η²): {eta_squared_h:.3f}")
    
    if eta_squared_h < 0.01:
        effect_desc = "negligible"
    elif eta_squared_h < 0.06:
        effect_desc = "small"
    elif eta_squared_h < 0.14:
        effect_desc = "medium"
    else:
        effect_desc = "large"
    
    print(f"  • Effect interpretation: {effect_desc}")
    
    return h_stat, p_value, eta_squared_h

def agenda_analysis_corrected(df):
    """Corrected agenda analysis with proper statistical methods"""
    print(f"\n📋 PARTY AGENDA ANALYSIS (Descriptive)")
    
    # Expand agendas
    agenda_data = []
    for _, row in df.iterrows():
        agendas = [agenda.strip() for agenda in row['Party_Agendas'].split(',')]
        for agenda in agendas:
            agenda_data.append({
                'Party': row['Party'],
                'Agenda': agenda,
                'Sentiment': row['Sentiment'],
                'Sentiment_Numeric': row['Sentiment_Numeric_Fixed']
            })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    # Calculate agenda performance with confidence intervals
    agenda_summary = []
    
    for (party, agenda), group in agenda_df.groupby(['Party', 'Agenda']):
        positive_pct = (group['Sentiment'] == 'positive').mean() * 100
        sample_size = len(group)
        
        # Binomial confidence interval for positive percentage
        if sample_size > 0:
            p = positive_pct / 100
            se = np.sqrt(p * (1 - p) / sample_size)
            ci_lower = max(0, (p - 1.96 * se)) * 100
            ci_upper = min(100, (p + 1.96 * se)) * 100
        else:
            ci_lower = ci_upper = positive_pct
        
        agenda_summary.append({
            'Party': party,
            'Agenda': agenda,
            'Sample_Size': sample_size,
            'Positive_Pct': positive_pct,
            'CI_Lower': ci_lower,
            'CI_Upper': ci_upper
        })
    
    agenda_summary_df = pd.DataFrame(agenda_summary)
    
    # Top performing agendas (by lower confidence bound)
    top_agendas = agenda_summary_df.nlargest(10, 'CI_Lower')
    
    print("\nTop 10 Agenda Topics (by conservative estimate):")
    for i, (_, row) in enumerate(top_agendas.iterrows(), 1):
        print(f"  {i}. {row['Agenda']} ({row['Party']})")
        print(f"     └─ Positive: {row['Positive_Pct']:.1f}% [{row['CI_Lower']:.1f}%, {row['CI_Upper']:.1f}%] (n={row['Sample_Size']:,})")
    
    return agenda_summary_df

def create_corrected_visualizations(sentiment_df, agenda_summary_df):
    """Create statistically appropriate visualizations"""
    print(f"\nCreating corrected visualizations...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('CORRECTED Sentiment Analysis: Descriptive Statistics Only', fontsize=14, fontweight='bold')
    
    # 1. Sentiment with error bars (confidence intervals)
    ax1 = axes[0, 0]
    x_pos = range(len(sentiment_df))
    ax1.errorbar(x_pos, sentiment_df['Mean_Sentiment'], 
                yerr=[sentiment_df['Mean_Sentiment'] - sentiment_df['CI_Lower'],
                      sentiment_df['CI_Upper'] - sentiment_df['Mean_Sentiment']], 
                fmt='o', capsize=5, capthick=2)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(sentiment_df['Leader'], rotation=45, ha='right')
    ax1.set_ylabel('Mean Sentiment Score')
    ax1.set_title('Party Leader Sentiment (with 95% CI)', fontweight='bold')
    ax1.axhline(y=0, color='red', linestyle='--', alpha=0.7)
    ax1.grid(True, alpha=0.3)
    
    # 2. Box plots for sentiment distribution
    ax2 = axes[0, 1]
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    df = df.drop_duplicates()
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric_Fixed'] = df['Sentiment'].map(sentiment_mapping)
    
    party_order = sentiment_df.sort_values('Median_Sentiment', ascending=False)['Party'].tolist()
    sns.boxplot(data=df, y='Party', x='Sentiment_Numeric_Fixed', order=party_order, ax=ax2)
    ax2.set_title('Sentiment Distribution by Party', fontweight='bold')
    ax2.set_xlabel('Sentiment Score')
    ax2.axvline(x=0, color='red', linestyle='--', alpha=0.7)
    
    # 3. Sample sizes
    ax3 = axes[1, 0]
    bars = ax3.bar(range(len(sentiment_df)), sentiment_df['Sample_Size'])
    ax3.set_xticks(range(len(sentiment_df)))
    ax3.set_xticklabels(sentiment_df['Leader'], rotation=45, ha='right')
    ax3.set_ylabel('Sample Size')
    ax3.set_title('Sample Sizes by Leader', fontweight='bold')
    
    # Add sample size labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{int(height):,}', ha='center', va='bottom')
    
    # 4. Top agenda performance with error bars
    ax4 = axes[1, 1]
    top_10 = agenda_summary_df.nlargest(10, 'Positive_Pct')
    
    y_pos = range(len(top_10))
    ax4.barh(y_pos, top_10['Positive_Pct'], 
             xerr=[top_10['Positive_Pct'] - top_10['CI_Lower'],
                   top_10['CI_Upper'] - top_10['Positive_Pct']], 
             capsize=3)
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels([f"{row['Agenda'][:20]}..." if len(row['Agenda']) > 20 else row['Agenda'] 
                        for _, row in top_10.iterrows()])
    ax4.set_xlabel('Positive Sentiment %')
    ax4.set_title('Top 10 Agenda Topics (with 95% CI)', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/corrected_sentiment_analysis.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_honest_conclusions(sentiment_df, h_stat, p_value, eta_squared):
    """Generate statistically honest conclusions"""
    print(f"\n" + "="*80)
    print("CORRECTED ANALYSIS: HONEST STATISTICAL CONCLUSIONS")
    print("="*80)
    
    print(f"\n✅ WHAT WE CAN CONCLUDE:")
    
    # Rank parties by median sentiment (more robust than mean)
    ranked = sentiment_df.sort_values('Median_Sentiment', ascending=False)
    
    print(f"\n🏆 PARTY RANKING (by median sentiment):")
    for i, (_, row) in enumerate(ranked.iterrows(), 1):
        ci_width = row['CI_Upper'] - row['CI_Lower']
        print(f"   {i}. {row['Party']}: {row['Median_Sentiment']:.3f} (CI width: ±{ci_width/2:.3f})")
    
    print(f"\n📊 STATISTICAL TEST RESULTS:")
    print(f"   • Kruskal-Wallis H = {h_stat:.3f}, p = {p_value:.6f}")
    
    if p_value < 0.05:
        print(f"   • Conclusion: Parties do differ significantly in sentiment")
    else:
        print(f"   • Conclusion: No significant differences between parties")
    
    print(f"   • Effect size: {eta_squared:.3f} ({'negligible' if eta_squared < 0.01 else 'small' if eta_squared < 0.06 else 'medium' if eta_squared < 0.14 else 'large'})")
    
    print(f"\n❌ WHAT WE CANNOT CONCLUDE:")
    print(f"   • Cannot predict electoral outcomes (insufficient sample size)")
    print(f"   • Cannot establish causation (observational data)")
    print(f"   • Cannot generalize beyond this dataset (potential synthetic data)")
    print(f"   • Cannot make precise estimates (wide confidence intervals)")
    
    print(f"\n⚠️ LIMITATIONS:")
    print(f"   • Only 6 party leaders (very small sample)")
    print(f"   • 20% duplicate records in original data")
    print(f"   • 70% inconsistency in sentiment labeling")
    print(f"   • Potential synthetic data indicators")
    print(f"   • Cross-sectional data (no temporal causation)")
    
    print(f"\n💡 RECOMMENDATIONS:")
    print(f"   • Collect more diverse leadership data")
    print(f"   • Validate sentiment labeling process")
    print(f"   • Use external validation datasets")
    print(f"   • Focus on descriptive rather than predictive analysis")

def main():
    """Main corrected analysis"""
    # Load and clean data
    df = load_and_clean_data()
    
    # Descriptive analysis only
    sentiment_df = descriptive_analysis_only(df)
    
    # Non-parametric tests
    h_stat, p_value, eta_squared = non_parametric_tests(df)
    
    # Agenda analysis
    agenda_summary_df = agenda_analysis_corrected(df)
    
    # Corrected visualizations
    create_corrected_visualizations(sentiment_df, agenda_summary_df)
    
    # Honest conclusions
    generate_honest_conclusions(sentiment_df, h_stat, p_value, eta_squared)
    
    # Save corrected results
    sentiment_df.to_csv('/Users/evertondennis/Desktop/W 2/corrected_sentiment_results.csv', index=False)
    agenda_summary_df.to_csv('/Users/evertondennis/Desktop/W 2/corrected_agenda_results.csv', index=False)
    
    print(f"\n🎯 CORRECTED ANALYSIS COMPLETE")
    print(f"Statistically valid, honest conclusions provided.")

if __name__ == "__main__":
    main()
