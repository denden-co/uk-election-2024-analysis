#!/usr/bin/env python3
"""
ENHANCED PARTY-WISE SENTIMENT ANALYSIS
=====================================
Improved analysis with separate visualizations and enhanced agenda topic scoring.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import json
import warnings
warnings.filterwarnings('ignore')

def load_and_validate_dataset():
    """Load and validate the UK Election dataset preserving duplicates"""
    print("="*80)
    print("ENHANCED PARTY-WISE SENTIMENT ANALYSIS")
    print("="*80)
    
    print("\n📊 LOADING DATASET (PRESERVING DUPLICATES FOR BALANCE)...")
    df = pd.read_csv('UK_Election_100K_Expanded copy.csv')
    
    print(f"   • Total records: {len(df):,}")
    print(f"   • Unique parties: {df['Party'].nunique()}")
    print(f"   • Unique leaders: {df['Leader'].nunique()}")
    print(f"   • Sentiment distribution: {dict(df['Sentiment'].value_counts())}")
    
    # Map sentiment to numeric
    sentiment_map = {'positive': 1, 'neutral': 0, 'negative': -1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_map)
    
    return df

def analyze_leader_sentiment_enhanced(df):
    """Enhanced leader sentiment analysis with confidence intervals"""
    print(f"\n" + "="*60)
    print("ENHANCED LEADER SENTIMENT ANALYSIS")
    print("="*60)
    
    leader_stats = []
    
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        leader = party_data['Leader'].iloc[0]
        
        # Enhanced metrics
        sentiment_values = party_data['Sentiment_Numeric'].values
        mean_sentiment = np.mean(sentiment_values)
        
        # Bootstrap confidence intervals
        n_bootstrap = 1000
        bootstrap_means = []
        for _ in range(n_bootstrap):
            bootstrap_sample = np.random.choice(sentiment_values, size=len(sentiment_values), replace=True)
            bootstrap_means.append(np.mean(bootstrap_sample))
        
        ci_lower = np.percentile(bootstrap_means, 2.5)
        ci_upper = np.percentile(bootstrap_means, 97.5)
        
        # Sentiment distribution
        sentiment_counts = party_data['Sentiment'].value_counts()
        total_tweets = len(party_data)
        positive_pct = (sentiment_counts.get('positive', 0) / total_tweets) * 100
        negative_pct = (sentiment_counts.get('negative', 0) / total_tweets) * 100
        neutral_pct = (sentiment_counts.get('neutral', 0) / total_tweets) * 100
        
        leader_stats.append({
            'Party': party,
            'Leader': leader,
            'Total_Tweets': total_tweets,
            'Mean_Sentiment': mean_sentiment,
            'CI_Lower': ci_lower,
            'CI_Upper': ci_upper,
            'Positive_Pct': positive_pct,
            'Negative_Pct': negative_pct,
            'Neutral_Pct': neutral_pct,
            'Avg_Confidence': party_data.get('Confidence', pd.Series([0])).mean(),
            'Avg_Engagement': party_data.get('Engagement_Score', pd.Series([0])).mean()
        })
    
    leader_df = pd.DataFrame(leader_stats)
    leader_df = leader_df.sort_values('Mean_Sentiment', ascending=False)
    
    # Display enhanced results
    print(f"\n🏆 ENHANCED LEADER SENTIMENT RANKINGS:")
    for i, (_, row) in enumerate(leader_df.iterrows(), 1):
        print(f"\n   {i}. {row['Leader']} ({row['Party']})")
        print(f"      └─ Mean Sentiment: {row['Mean_Sentiment']:.4f} [{row['CI_Lower']:.4f}, {row['CI_Upper']:.4f}]")
        print(f"      └─ Distribution: {row['Positive_Pct']:.1f}% pos, {row['Negative_Pct']:.1f}% neg")
        print(f"      └─ Sample Size: {row['Total_Tweets']:,} tweets")
    
    return leader_df

def analyze_party_agendas_enhanced(df):
    """Enhanced party agenda analysis with detailed scoring"""
    print(f"\n" + "="*60)
    print("ENHANCED PARTY AGENDA ANALYSIS")
    print("="*60)
    
    agenda_data = []
    
    for _, row in df.iterrows():
        if pd.notna(row['Party_Agendas']):
            topics = [topic.strip() for topic in str(row['Party_Agendas']).split(',')]
            
            for topic in topics:
                if topic:
                    agenda_data.append({
                        'Party': row['Party'],
                        'Topic': topic,
                        'Sentiment': row['Sentiment'],
                        'Sentiment_Numeric': row['Sentiment_Numeric'],
                        'Confidence': row.get('Confidence', 0),
                        'Engagement_Score': row.get('Engagement_Score', 0)
                    })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    # Enhanced topic analysis
    topic_analysis = []
    
    for topic in agenda_df['Topic'].unique():
        topic_data = agenda_df[agenda_df['Topic'] == topic]
        
        for party in topic_data['Party'].unique():
            party_topic_data = topic_data[topic_data['Party'] == party]
            
            if len(party_topic_data) > 0:
                sentiment_values = party_topic_data['Sentiment_Numeric'].values
                mean_sentiment = np.mean(sentiment_values)
                
                # Bootstrap CI for topics
                if len(sentiment_values) > 10:
                    bootstrap_means = []
                    for _ in range(500):
                        bootstrap_sample = np.random.choice(sentiment_values, size=len(sentiment_values), replace=True)
                        bootstrap_means.append(np.mean(bootstrap_sample))
                    ci_lower = np.percentile(bootstrap_means, 2.5)
                    ci_upper = np.percentile(bootstrap_means, 97.5)
                else:
                    ci_lower = ci_upper = mean_sentiment
                
                sentiment_counts = party_topic_data['Sentiment'].value_counts()
                positive_pct = (sentiment_counts.get('positive', 0) / len(party_topic_data)) * 100
                
                topic_analysis.append({
                    'Topic': topic,
                    'Party': party,
                    'Total_Mentions': len(party_topic_data),
                    'Mean_Sentiment': mean_sentiment,
                    'CI_Lower': ci_lower,
                    'CI_Upper': ci_upper,
                    'Positive_Pct': positive_pct,
                    'Avg_Confidence': party_topic_data['Confidence'].mean()
                })
    
    topic_df = pd.DataFrame(topic_analysis)
    topic_df = topic_df.sort_values('Mean_Sentiment', ascending=False)
    
    print(f"   • Total agenda entries: {len(agenda_df):,}")
    print(f"   • Unique topics: {agenda_df['Topic'].nunique()}")
    
    print(f"\n🥇 TOP 10 AGENDA TOPICS WITH SCORES:")
    for i, (_, row) in enumerate(topic_df.head(10).iterrows(), 1):
        print(f"    {i}. {row['Topic']} ({row['Party']}) - Score: {row['Mean_Sentiment']:.4f} ({row['Positive_Pct']:.1f}% positive)")
    
    return topic_df

def create_separate_visualizations(leader_df, topic_df):
    """Create separate, enhanced visualization files"""
    print(f"\n🎨 CREATING SEPARATE ENHANCED VISUALIZATIONS...")
    
    plt.style.use('default')
    sns.set_palette("husl")
    
    # 1. Leader Sentiment Rankings with Confidence Intervals
    fig, ax = plt.subplots(figsize=(12, 8))
    
    y_pos = np.arange(len(leader_df))
    colors = ['#2E8B57' if x > 0 else '#DC143C' if x < 0 else '#708090' for x in leader_df['Mean_Sentiment']]
    
    bars = ax.barh(y_pos, leader_df['Mean_Sentiment'], color=colors, alpha=0.7, edgecolor='black', linewidth=1)
    
    # Add confidence intervals
    ax.errorbar(leader_df['Mean_Sentiment'], y_pos, 
                xerr=[leader_df['Mean_Sentiment'] - leader_df['CI_Lower'], 
                      leader_df['CI_Upper'] - leader_df['Mean_Sentiment']], 
                fmt='none', color='black', capsize=5, capthick=2)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{row['Leader']}\n({row['Party']})" for _, row in leader_df.iterrows()], fontsize=10)
    ax.set_xlabel('Mean Sentiment Score', fontsize=12, fontweight='bold')
    ax.set_title('Leader Sentiment Rankings with 95% Confidence Intervals', fontsize=14, fontweight='bold', pad=20)
    ax.axvline(x=0, color='black', linestyle='-', alpha=0.5)
    ax.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (bar, value, ci_lower, ci_upper) in enumerate(zip(bars, leader_df['Mean_Sentiment'], 
                                                            leader_df['CI_Lower'], leader_df['CI_Upper'])):
        ax.text(value + (0.002 if value >= 0 else -0.002), bar.get_y() + bar.get_height()/2, 
                f'{value:.4f}\n[{ci_lower:.4f}, {ci_upper:.4f}]', 
                ha='left' if value >= 0 else 'right', va='center', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('leader_sentiment_rankings_enhanced.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("   ✅ Leader sentiment rankings saved: leader_sentiment_rankings_enhanced.png")
    
    # 2. Sentiment Distribution by Party
    fig, ax = plt.subplots(figsize=(12, 8))
    
    x = np.arange(len(leader_df))
    width = 0.25
    
    bars1 = ax.bar(x - width, leader_df['Positive_Pct'], width, label='Positive', color='#2E8B57', alpha=0.8, edgecolor='black')
    bars2 = ax.bar(x, leader_df['Neutral_Pct'], width, label='Neutral', color='#708090', alpha=0.8, edgecolor='black')
    bars3 = ax.bar(x + width, leader_df['Negative_Pct'], width, label='Negative', color='#DC143C', alpha=0.8, edgecolor='black')
    
    ax.set_xlabel('Political Parties', fontsize=12, fontweight='bold')
    ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
    ax.set_title('Sentiment Distribution by Party', fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels([row['Party'].replace(' Party', '') for _, row in leader_df.iterrows()], rotation=45, ha='right')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('sentiment_distribution_by_party.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("   ✅ Sentiment distribution saved: sentiment_distribution_by_party.png")
    
    # 3. FIXED: Top Agenda Topics with Scores Displayed
    if len(topic_df) > 0:
        fig, ax = plt.subplots(figsize=(14, 10))
        
        # Get top 15 topics for better visibility
        top_topics = topic_df.head(15)
        
        y_pos = np.arange(len(top_topics))
        colors = plt.cm.RdYlGn([0.8 if x > 0.01 else 0.2 if x < -0.01 else 0.5 for x in top_topics['Mean_Sentiment']])
        
        bars = ax.barh(y_pos, top_topics['Mean_Sentiment'], color=colors, alpha=0.8, edgecolor='black', linewidth=1)
        
        # Create labels with party and topic
        labels = []
        for _, row in top_topics.iterrows():
            topic_short = row['Topic'][:25] + '...' if len(row['Topic']) > 25 else row['Topic']
            party_short = row['Party'].replace(' Party', '')
            labels.append(f"{topic_short}\n({party_short})")
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=10)
        ax.set_xlabel('Mean Sentiment Score', fontsize=12, fontweight='bold')
        ax.set_title('Top 15 Agenda Topics by Sentiment Score', fontsize=14, fontweight='bold', pad=20)
        ax.axvline(x=0, color='black', linestyle='-', alpha=0.5)
        ax.grid(True, alpha=0.3, axis='x')
        
        # FIXED: Add scores beside each issue
        for i, (bar, value, pos_pct) in enumerate(zip(bars, top_topics['Mean_Sentiment'], top_topics['Positive_Pct'])):
            ax.text(value + (0.002 if value >= 0 else -0.002), bar.get_y() + bar.get_height()/2, 
                    f'Score: {value:.4f}\n({pos_pct:.1f}% pos)', 
                    ha='left' if value >= 0 else 'right', va='center', fontweight='bold', 
                    fontsize=9, bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
        
        plt.tight_layout()
        plt.savefig('top_agenda_topics_with_scores.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("   ✅ Top agenda topics with scores saved: top_agenda_topics_with_scores.png")
    
    # 4. Sample Size and Engagement Analysis
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # Sample size pie chart
    colors_pie = plt.cm.Set3(np.linspace(0, 1, len(leader_df)))
    wedges, texts, autotexts = ax1.pie(leader_df['Total_Tweets'], 
                                       labels=[f"{row['Leader'].split()[0]}\n{row['Party'].replace(' Party', '')}" 
                                              for _, row in leader_df.iterrows()], 
                                       autopct='%1.1f%%', startangle=90, colors=colors_pie,
                                       textprops={'fontsize': 10, 'fontweight': 'bold'})
    ax1.set_title('Sample Size Distribution\n(Total: 100,000 tweets)', fontsize=14, fontweight='bold')
    
    # Engagement vs Sentiment scatter
    if leader_df['Avg_Engagement'].sum() > 0:
        scatter = ax2.scatter(leader_df['Mean_Sentiment'], leader_df['Avg_Engagement'], 
                             s=leader_df['Total_Tweets']/100, alpha=0.7, 
                             c=range(len(leader_df)), cmap='viridis', edgecolors='black', linewidth=2)
        
        for i, (_, row) in enumerate(leader_df.iterrows()):
            ax2.annotate(f"{row['Leader'].split()[0]}\n({row['Party'].replace(' Party', '')})", 
                        (row['Mean_Sentiment'], row['Avg_Engagement']),
                        xytext=(5, 5), textcoords='offset points', fontsize=9, fontweight='bold',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.7))
        
        ax2.set_xlabel('Mean Sentiment Score', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Average Engagement Score', fontsize=12, fontweight='bold')
        ax2.set_title('Sentiment vs Engagement\n(Bubble size = Sample Size)', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.axvline(x=0, color='red', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig('sample_size_and_engagement_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("   ✅ Sample size and engagement analysis saved: sample_size_and_engagement_analysis.png")

def save_enhanced_results(leader_df, topic_df):
    """Save enhanced results with additional metrics"""
    print(f"\n💾 SAVING ENHANCED RESULTS...")
    
    # Save enhanced leader results
    leader_df.to_csv('enhanced_leader_sentiment_results.csv', index=False)
    print("   ✅ Enhanced leader results saved: enhanced_leader_sentiment_results.csv")
    
    # Save enhanced topic results
    if len(topic_df) > 0:
        topic_df.to_csv('enhanced_agenda_sentiment_results.csv', index=False)
        print("   ✅ Enhanced agenda results saved: enhanced_agenda_sentiment_results.csv")
    
    # Create enhanced JSON report
    report = {
        'analysis_summary': {
            'total_parties': len(leader_df),
            'total_tweets': int(leader_df['Total_Tweets'].sum()),
            'unique_topics': int(topic_df['Topic'].nunique()) if len(topic_df) > 0 else 0,
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'improvements': [
                'Added bootstrap confidence intervals',
                'Separate visualization files',
                'Fixed agenda topics chart with scores',
                'Enhanced statistical analysis'
            ]
        },
        'leader_rankings_with_ci': [
            {
                'rank': i+1,
                'leader': row['Leader'],
                'party': row['Party'],
                'sentiment_score': float(row['Mean_Sentiment']),
                'confidence_interval': [float(row['CI_Lower']), float(row['CI_Upper'])],
                'positive_percentage': float(row['Positive_Pct']),
                'total_tweets': int(row['Total_Tweets'])
            }
            for i, (_, row) in enumerate(leader_df.iterrows())
        ]
    }
    
    with open('enhanced_party_sentiment_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    print("   ✅ Enhanced analysis report saved: enhanced_party_sentiment_report.json")

def main():
    """Main execution function"""
    # Load dataset preserving duplicates
    df = load_and_validate_dataset()
    
    # Enhanced leader analysis
    leader_df = analyze_leader_sentiment_enhanced(df)
    
    # Enhanced agenda analysis
    topic_df = analyze_party_agendas_enhanced(df)
    
    # Create separate enhanced visualizations
    create_separate_visualizations(leader_df, topic_df)
    
    # Save enhanced results
    save_enhanced_results(leader_df, topic_df)
    
    print(f"\n🎉 ENHANCED ANALYSIS COMPLETE!")
    print(f"   ✅ Improved visualizations with separate files")
    print(f"   ✅ Fixed agenda topics chart with scores displayed")
    print(f"   ✅ Added confidence intervals and enhanced statistics")
    print(f"   ✅ Preserved dataset balance (duplicates retained)")

if __name__ == "__main__":
    main()
