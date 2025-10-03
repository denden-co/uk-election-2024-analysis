#!/usr/bin/env python3
"""
Comprehensive Party-wise Sentiment Analysis
Analyzing sentiment patterns for party leaders and party agendas with full dataset
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

plt.style.use('default')
sns.set_palette("husl")

def load_and_validate_data():
    """Load and validate dataset structure"""
    print("="*80)
    print("COMPREHENSIVE PARTY-WISE SENTIMENT ANALYSIS")
    print("="*80)
    
    df = pd.read_csv('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    print(f"\n📊 DATASET VALIDATION:")
    print(f"   • Total records: {len(df):,} (including duplicates for balance)")
    print(f"   • Parties: {df['Party'].nunique()} ({list(df['Party'].unique())})")
    print(f"   • Leaders: {df['Leader'].nunique()} ({list(df['Leader'].unique())})")
    
    # Sentiment distribution
    sentiment_counts = df['Sentiment'].value_counts()
    for sentiment, count in sentiment_counts.items():
        pct = (count / len(df)) * 100
        print(f"   • {sentiment.capitalize()}: {count:,} ({pct:.1f}%)")
    
    # Convert sentiment to numeric
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_mapping)
    
    return df

def analyze_leader_sentiment_comprehensive(df):
    """Comprehensive leader sentiment analysis"""
    print(f"\n" + "="*60)
    print("COMPREHENSIVE LEADER SENTIMENT ANALYSIS")
    print("="*60)
    
    leader_analysis = []
    
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        leader = party_data['Leader'].iloc[0]
        sentiment_values = party_data['Sentiment_Numeric']
        
        # Bootstrap confidence intervals
        n_bootstrap = 1000
        bootstrap_means = []
        np.random.seed(42)
        
        for _ in range(n_bootstrap):
            sample = np.random.choice(sentiment_values, size=len(sentiment_values), replace=True)
            bootstrap_means.append(np.mean(sample))
        
        ci_lower = np.percentile(bootstrap_means, 2.5)
        ci_upper = np.percentile(bootstrap_means, 97.5)
        
        # Sentiment distribution
        sentiment_dist = party_data['Sentiment'].value_counts()
        total_tweets = len(party_data)
        
        leader_analysis.append({
            'Party': party,
            'Leader': leader,
            'Sample_Size': total_tweets,
            'Mean_Sentiment': sentiment_values.mean(),
            'CI_Lower': ci_lower,
            'CI_Upper': ci_upper,
            'Positive_Pct': (sentiment_dist.get('positive', 0) / total_tweets) * 100,
            'Negative_Pct': (sentiment_dist.get('negative', 0) / total_tweets) * 100,
            'Neutral_Pct': (sentiment_dist.get('neutral', 0) / total_tweets) * 100,
            'Avg_Confidence': party_data['Confidence'].mean(),
            'Avg_Engagement': party_data['Engagement_Score'].mean()
        })
    
    leader_df = pd.DataFrame(leader_analysis)
    leader_df = leader_df.sort_values('Mean_Sentiment', ascending=False)
    
    print(f"\n🏆 LEADER SENTIMENT RANKINGS:")
    for i, (_, row) in enumerate(leader_df.iterrows(), 1):
        sentiment_desc = "Positive" if row['Mean_Sentiment'] > 0.1 else "Negative" if row['Mean_Sentiment'] < -0.1 else "Neutral"
        print(f"\n   {i}. {row['Leader']} ({row['Party']})")
        print(f"      └─ Mean Sentiment: {row['Mean_Sentiment']:.3f} [{row['CI_Lower']:.3f}, {row['CI_Upper']:.3f}] ({sentiment_desc})")
        print(f"      └─ Distribution: {row['Positive_Pct']:.1f}% pos, {row['Negative_Pct']:.1f}% neg, {row['Neutral_Pct']:.1f}% neutral")
        print(f"      └─ Sample Size: {row['Sample_Size']:,} tweets")
    
    return leader_df

def analyze_party_agenda_sentiment(df):
    """Detailed party agenda sentiment analysis"""
    print(f"\n" + "="*60)
    print("PARTY AGENDA SENTIMENT ANALYSIS")
    print("="*60)
    
    # Expand party agendas
    agenda_data = []
    for _, row in df.iterrows():
        if pd.notna(row['Party_Agendas']):
            agendas = [agenda.strip() for agenda in row['Party_Agendas'].split(',')]
            for agenda in agendas:
                agenda_data.append({
                    'Party': row['Party'],
                    'Agenda_Topic': agenda,
                    'Sentiment': row['Sentiment'],
                    'Sentiment_Numeric': row['Sentiment_Numeric'],
                    'Confidence': row['Confidence'],
                    'Engagement_Score': row['Engagement_Score']
                })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    print(f"\n📋 AGENDA ANALYSIS:")
    print(f"   • Total agenda entries: {len(agenda_df):,}")
    print(f"   • Unique topics: {agenda_df['Agenda_Topic'].nunique()}")
    
    # Calculate agenda statistics
    agenda_analysis = []
    
    for (party, topic), group in agenda_df.groupby(['Party', 'Agenda_Topic']):
        positive_counts = (group['Sentiment'] == 'positive').sum()
        total_counts = len(group)
        positive_pct = (positive_counts / total_counts) * 100
        
        agenda_analysis.append({
            'Party': party,
            'Agenda_Topic': topic,
            'Sample_Size': total_counts,
            'Mean_Sentiment': group['Sentiment_Numeric'].mean(),
            'Positive_Pct': positive_pct,
            'Avg_Confidence': group['Confidence'].mean(),
            'Avg_Engagement': group['Engagement_Score'].mean()
        })
    
    agenda_results_df = pd.DataFrame(agenda_analysis)
    
    # Top performing agendas
    top_agendas = agenda_results_df.nlargest(10, 'Positive_Pct')
    
    print(f"\n🥇 TOP 10 PERFORMING AGENDA TOPICS:")
    for i, (_, row) in enumerate(top_agendas.iterrows(), 1):
        print(f"   {i:2d}. {row['Agenda_Topic']} ({row['Party']}) - {row['Positive_Pct']:.1f}% positive")
    
    return agenda_results_df

def perform_statistical_testing(df):
    """Statistical significance testing"""
    print(f"\n" + "="*60)
    print("STATISTICAL SIGNIFICANCE TESTING")
    print("="*60)
    
    # Kruskal-Wallis test for party differences
    party_groups = [group['Sentiment_Numeric'].values for name, group in df.groupby('Party')]
    h_stat, p_value = stats.kruskal(*party_groups)
    
    print(f"\n🧪 PARTY SENTIMENT DIFFERENCES:")
    print(f"   • Kruskal-Wallis H-statistic: {h_stat:.3f}")
    print(f"   • p-value: {p_value:.6f}")
    
    if p_value < 0.05:
        print(f"   • Result: ✅ Significant differences between parties")
    else:
        print(f"   • Result: ❌ No significant differences between parties")
    
    # Effect size
    n_total = len(df)
    k_groups = len(party_groups)
    eta_squared = (h_stat - k_groups + 1) / (n_total - k_groups)
    
    effect_desc = ("large" if eta_squared > 0.14 else 
                  "medium" if eta_squared > 0.06 else 
                  "small" if eta_squared > 0.01 else "negligible")
    
    print(f"   • Effect size (η²): {eta_squared:.6f} ({effect_desc})")
    
    return {'h_stat': h_stat, 'p_value': p_value, 'eta_squared': eta_squared}

def create_visualizations(df, leader_df, agenda_results_df):
    """Create comprehensive visualizations"""
    print(f"\n🎨 CREATING VISUALIZATIONS...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Party-wise Sentiment Analysis Dashboard', fontsize=16, fontweight='bold')
    
    # 1. Leader sentiment with error bars
    ax1 = axes[0, 0]
    x_pos = range(len(leader_df))
    ax1.errorbar(x_pos, leader_df['Mean_Sentiment'], 
                yerr=[leader_df['Mean_Sentiment'] - leader_df['CI_Lower'],
                      leader_df['CI_Upper'] - leader_df['Mean_Sentiment']], 
                fmt='o', capsize=5, markersize=8)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(leader_df['Leader'], rotation=45, ha='right')
    ax1.set_ylabel('Mean Sentiment Score')
    ax1.set_title('Leader Sentiment (95% CI)', fontweight='bold')
    ax1.axhline(y=0, color='red', linestyle='--', alpha=0.7)
    ax1.grid(True, alpha=0.3)
    
    # 2. Sentiment distribution by party
    ax2 = axes[0, 1]
    sentiment_data = []
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        for sentiment in ['positive', 'negative', 'neutral']:
            count = (party_data['Sentiment'] == sentiment).sum()
            pct = (count / len(party_data)) * 100
            sentiment_data.append({'Party': party, 'Sentiment': sentiment.capitalize(), 'Percentage': pct})
    
    dist_df = pd.DataFrame(sentiment_data)
    sns.barplot(data=dist_df, x='Party', y='Percentage', hue='Sentiment', ax=ax2)
    ax2.set_title('Sentiment Distribution by Party', fontweight='bold')
    ax2.tick_params(axis='x', rotation=45)
    
    # 3. Top agenda topics
    ax3 = axes[1, 0]
    top_10 = agenda_results_df.nlargest(10, 'Positive_Pct')
    bars = ax3.barh(range(len(top_10)), top_10['Positive_Pct'])
    ax3.set_yticks(range(len(top_10)))
    ax3.set_yticklabels([f"{row['Agenda_Topic'][:15]}..." if len(row['Agenda_Topic']) > 15 
                        else row['Agenda_Topic'] for _, row in top_10.iterrows()])
    ax3.set_xlabel('Positive Sentiment %')
    ax3.set_title('Top 10 Agenda Topics', fontweight='bold')
    
    # 4. Party sample sizes
    ax4 = axes[1, 1]
    sample_sizes = df['Party'].value_counts()
    bars = ax4.bar(range(len(sample_sizes)), sample_sizes.values)
    ax4.set_xticks(range(len(sample_sizes)))
    ax4.set_xticklabels(sample_sizes.index, rotation=45, ha='right')
    ax4.set_ylabel('Number of Tweets')
    ax4.set_title('Sample Size by Party', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/party_sentiment_comprehensive_dashboard.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_report(df, leader_df, agenda_results_df, stats_results):
    """Generate comprehensive report"""
    print(f"\n" + "="*80)
    print("COMPREHENSIVE ANALYSIS REPORT")
    print("="*80)
    
    best_leader = leader_df.iloc[0]
    worst_leader = leader_df.iloc[-1]
    
    print(f"\n📊 EXECUTIVE SUMMARY:")
    print(f"   • Dataset: {len(df):,} tweets (duplicates retained for balance)")
    print(f"   • Most Positive Leader: {best_leader['Leader']} ({best_leader['Party']}) - {best_leader['Mean_Sentiment']:.3f}")
    print(f"   • Most Negative Leader: {worst_leader['Leader']} ({worst_leader['Party']}) - {worst_leader['Mean_Sentiment']:.3f}")
    
    print(f"\n📈 STATISTICAL VALIDATION:")
    significance = "Significant" if stats_results['p_value'] < 0.05 else "Not Significant"
    print(f"   • Kruskal-Wallis Test: H={stats_results['h_stat']:.3f}, p={stats_results['p_value']:.6f} ({significance})")
    print(f"   • Effect Size: η²={stats_results['eta_squared']:.6f}")
    
    best_agenda = agenda_results_df.loc[agenda_results_df['Positive_Pct'].idxmax()]
    print(f"\n📋 AGENDA INSIGHTS:")
    print(f"   • Best Topic: {best_agenda['Agenda_Topic']} ({best_agenda['Party']}) - {best_agenda['Positive_Pct']:.1f}%")
    print(f"   • Total Topics: {agenda_results_df['Agenda_Topic'].nunique()}")

def save_results(leader_df, agenda_results_df):
    """Save results to files"""
    print(f"\n💾 SAVING RESULTS...")
    
    leader_df.to_csv('/Users/evertondennis/Desktop/W 2/comprehensive_leader_results.csv', index=False)
    agenda_results_df.to_csv('/Users/evertondennis/Desktop/W 2/comprehensive_agenda_results.csv', index=False)
    
    print(f"   ✅ Files saved: comprehensive_leader_results.csv, comprehensive_agenda_results.csv")

def main():
    """Main analysis function"""
    df = load_and_validate_data()
    leader_df = analyze_leader_sentiment_comprehensive(df)
    agenda_results_df = analyze_party_agenda_sentiment(df)
    stats_results = perform_statistical_testing(df)
    create_visualizations(df, leader_df, agenda_results_df)
    generate_report(df, leader_df, agenda_results_df, stats_results)
    save_results(leader_df, agenda_results_df)
    
    print(f"\n🎉 COMPREHENSIVE ANALYSIS COMPLETE!")

if __name__ == "__main__":
    main()
