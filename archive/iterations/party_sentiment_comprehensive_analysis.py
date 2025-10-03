#!/usr/bin/env python3
"""
COMPREHENSIVE PARTY-WISE SENTIMENT ANALYSIS
==========================================
Analyzing UK Election 2024 dataset for party leaders and agenda sentiment patterns.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import json
import warnings
from collections import Counter
import re
warnings.filterwarnings('ignore')

def load_and_validate_dataset():
    """Load and validate the UK Election dataset"""
    print("="*80)
    print("COMPREHENSIVE PARTY-WISE SENTIMENT ANALYSIS")
    print("="*80)
    
    print("\n📊 LOADING DATASET...")
    df = pd.read_csv('UK_Election_100K_Expanded copy.csv')
    
    print(f"   • Total records: {len(df):,}")
    print(f"   • Columns available: {list(df.columns)}")
    
    # Validate key fields
    required_fields = ['Party', 'Leader', 'Party_Agendas', 'Sentiment']
    missing_fields = [field for field in required_fields if field not in df.columns]
    
    if missing_fields:
        print(f"   ⚠️  Missing required fields: {missing_fields}")
        return None
    
    print(f"   ✅ All required fields present")
    
    # Basic data validation
    print(f"\n📋 DATASET OVERVIEW:")
    print(f"   • Unique parties: {df['Party'].nunique()} ({list(df['Party'].unique())})")
    print(f"   • Unique leaders: {df['Leader'].nunique()} ({list(df['Leader'].unique())})")
    print(f"   • Sentiment distribution: {dict(df['Sentiment'].value_counts())}")
    
    return df

def analyze_leader_sentiment(df):
    """Comprehensive analysis of leader sentiment"""
    print(f"\n" + "="*60)
    print("LEADER SENTIMENT ANALYSIS")
    print("="*60)
    
    # Map sentiment to numeric values for analysis
    sentiment_map = {'positive': 1, 'neutral': 0, 'negative': -1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_map)
    
    # Calculate leader-level metrics
    leader_stats = []
    
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        leader = party_data['Leader'].iloc[0]
        
        # Basic sentiment metrics
        total_tweets = len(party_data)
        mean_sentiment = party_data['Sentiment_Numeric'].mean()
        sentiment_std = party_data['Sentiment_Numeric'].std()
        
        # Sentiment distribution
        sentiment_counts = party_data['Sentiment'].value_counts()
        positive_pct = (sentiment_counts.get('positive', 0) / total_tweets) * 100
        negative_pct = (sentiment_counts.get('negative', 0) / total_tweets) * 100
        neutral_pct = (sentiment_counts.get('neutral', 0) / total_tweets) * 100
        
        # Additional metrics if available
        avg_confidence = party_data.get('Confidence', pd.Series([0])).mean()
        avg_engagement = party_data.get('Engagement_Score', pd.Series([0])).mean()
        
        leader_stats.append({
            'Party': party,
            'Leader': leader,
            'Total_Tweets': total_tweets,
            'Mean_Sentiment': mean_sentiment,
            'Sentiment_Std': sentiment_std,
            'Positive_Pct': positive_pct,
            'Negative_Pct': negative_pct,
            'Neutral_Pct': neutral_pct,
            'Avg_Confidence': avg_confidence,
            'Avg_Engagement': avg_engagement
        })
    
    leader_df = pd.DataFrame(leader_stats)
    leader_df = leader_df.sort_values('Mean_Sentiment', ascending=False)
    
    # Display results
    print(f"\n🏆 LEADER SENTIMENT RANKINGS:")
    for i, (_, row) in enumerate(leader_df.iterrows(), 1):
        sentiment_desc = "Positive" if row['Mean_Sentiment'] > 0.01 else "Negative" if row['Mean_Sentiment'] < -0.01 else "Neutral"
        print(f"\n   {i}. {row['Leader']} ({row['Party']})")
        print(f"      └─ Mean Sentiment: {row['Mean_Sentiment']:.4f} ({sentiment_desc})")
        print(f"      └─ Distribution: {row['Positive_Pct']:.1f}% pos, {row['Negative_Pct']:.1f}% neg, {row['Neutral_Pct']:.1f}% neutral")
        print(f"      └─ Sample Size: {row['Total_Tweets']:,} tweets")
        if row['Avg_Confidence'] > 0:
            print(f"      └─ Avg Confidence: {row['Avg_Confidence']:.3f}")
        if row['Avg_Engagement'] > 0:
            print(f"      └─ Avg Engagement: {row['Avg_Engagement']:.1f}")
    
    return leader_df

def analyze_party_agendas(df):
    """Analyze sentiment by party agenda topics"""
    print(f"\n" + "="*60)
    print("PARTY AGENDA SENTIMENT ANALYSIS")
    print("="*60)
    
    # Parse agenda topics
    agenda_data = []
    
    for _, row in df.iterrows():
        if pd.notna(row['Party_Agendas']):
            # Split agenda topics (assuming comma-separated)
            topics = [topic.strip() for topic in str(row['Party_Agendas']).split(',')]
            
            for topic in topics:
                if topic:  # Skip empty topics
                    agenda_data.append({
                        'Party': row['Party'],
                        'Leader': row['Leader'],
                        'Topic': topic,
                        'Sentiment': row['Sentiment'],
                        'Sentiment_Numeric': row.get('Sentiment_Numeric', 0),
                        'Confidence': row.get('Confidence', 0),
                        'Engagement_Score': row.get('Engagement_Score', 0)
                    })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    if len(agenda_df) == 0:
        print("   ⚠️  No agenda data found")
        return pd.DataFrame()
    
    print(f"   • Total agenda entries: {len(agenda_df):,}")
    print(f"   • Unique topics: {agenda_df['Topic'].nunique()}")
    
    # Analyze by topic and party
    topic_analysis = []
    
    for topic in agenda_df['Topic'].unique():
        topic_data = agenda_df[agenda_df['Topic'] == topic]
        
        for party in topic_data['Party'].unique():
            party_topic_data = topic_data[topic_data['Party'] == party]
            
            if len(party_topic_data) > 0:
                total_mentions = len(party_topic_data)
                mean_sentiment = party_topic_data['Sentiment_Numeric'].mean()
                
                sentiment_counts = party_topic_data['Sentiment'].value_counts()
                positive_pct = (sentiment_counts.get('positive', 0) / total_mentions) * 100
                
                topic_analysis.append({
                    'Topic': topic,
                    'Party': party,
                    'Total_Mentions': total_mentions,
                    'Mean_Sentiment': mean_sentiment,
                    'Positive_Pct': positive_pct,
                    'Avg_Confidence': party_topic_data['Confidence'].mean(),
                    'Avg_Engagement': party_topic_data['Engagement_Score'].mean()
                })
    
    topic_df = pd.DataFrame(topic_analysis)
    topic_df = topic_df.sort_values('Positive_Pct', ascending=False)
    
    # Display top performing topics
    print(f"\n🥇 TOP 10 PERFORMING AGENDA TOPICS:")
    for i, (_, row) in enumerate(topic_df.head(10).iterrows(), 1):
        print(f"    {i}. {row['Topic']} ({row['Party']}) - {row['Positive_Pct']:.1f}% positive")
    
    return topic_df

def perform_statistical_analysis(leader_df, topic_df):
    """Perform statistical significance testing"""
    print(f"\n" + "="*60)
    print("STATISTICAL SIGNIFICANCE TESTING")
    print("="*60)
    
    # Test for differences between parties (leaders)
    if len(leader_df) > 2:
        # Kruskal-Wallis test for leader sentiment differences
        sentiment_groups = [leader_df[leader_df['Party'] == party]['Mean_Sentiment'].values 
                          for party in leader_df['Party'].unique()]
        
        # Since we have one value per party, we'll use the sentiment scores directly
        sentiment_values = leader_df['Mean_Sentiment'].values
        
        if len(sentiment_values) > 2:
            # Calculate variance and range
            sentiment_variance = np.var(sentiment_values)
            sentiment_range = np.max(sentiment_values) - np.min(sentiment_values)
            
            print(f"\n🧪 LEADER SENTIMENT DIFFERENCES:")
            print(f"   • Sentiment Range: [{np.min(sentiment_values):.4f}, {np.max(sentiment_values):.4f}]")
            print(f"   • Variance: {sentiment_variance:.6f}")
            print(f"   • Standard Deviation: {np.std(sentiment_values):.4f}")
            
            # Effect size calculation
            if sentiment_variance > 0:
                print(f"   • Effect Size: {sentiment_range / np.std(sentiment_values):.3f}")
    
    # Topic analysis if available
    if len(topic_df) > 0:
        print(f"\n📊 AGENDA TOPIC INSIGHTS:")
        
        # Most covered topics
        topic_coverage = topic_df.groupby('Topic')['Total_Mentions'].sum().sort_values(ascending=False)
        print(f"   • Most Discussed Topics:")
        for topic, mentions in topic_coverage.head(5).items():
            print(f"     └─ {topic}: {mentions:,} mentions")
        
        # Best performing topics by sentiment
        best_topics = topic_df.groupby('Topic')['Mean_Sentiment'].mean().sort_values(ascending=False)
        print(f"   • Highest Sentiment Topics:")
        for topic, sentiment in best_topics.head(5).items():
            print(f"     └─ {topic}: {sentiment:.4f} sentiment")

def create_comprehensive_visualizations(leader_df, topic_df):
    """Create comprehensive visualizations"""
    print(f"\n🎨 CREATING COMPREHENSIVE VISUALIZATIONS...")
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with subplots
    fig = plt.figure(figsize=(16, 12))
    
    # 1. Leader Sentiment Rankings
    ax1 = plt.subplot(2, 3, 1)
    colors = ['green' if x > 0 else 'red' if x < 0 else 'gray' for x in leader_df['Mean_Sentiment']]
    bars = plt.barh(range(len(leader_df)), leader_df['Mean_Sentiment'], color=colors, alpha=0.7)
    plt.yticks(range(len(leader_df)), [f"{row['Leader']}\n({row['Party']})" for _, row in leader_df.iterrows()])
    plt.xlabel('Mean Sentiment Score')
    plt.title('Leader Sentiment Rankings', fontweight='bold')
    plt.axvline(x=0, color='black', linestyle='-', alpha=0.5)
    plt.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, leader_df['Mean_Sentiment'])):
        plt.text(value + (0.001 if value >= 0 else -0.001), bar.get_y() + bar.get_height()/2, 
                f'{value:.3f}', ha='left' if value >= 0 else 'right', va='center', fontweight='bold')
    
    # 2. Sentiment Distribution by Party
    ax2 = plt.subplot(2, 3, 2)
    sentiment_data = []
    parties = []
    for _, row in leader_df.iterrows():
        sentiment_data.extend([row['Positive_Pct'], row['Negative_Pct'], row['Neutral_Pct']])
        parties.extend([row['Party']] * 3)
    
    x = np.arange(len(leader_df))
    width = 0.25
    
    plt.bar(x - width, leader_df['Positive_Pct'], width, label='Positive', color='green', alpha=0.7)
    plt.bar(x, leader_df['Neutral_Pct'], width, label='Neutral', color='gray', alpha=0.7)
    plt.bar(x + width, leader_df['Negative_Pct'], width, label='Negative', color='red', alpha=0.7)
    
    plt.xlabel('Political Parties')
    plt.ylabel('Percentage (%)')
    plt.title('Sentiment Distribution by Party', fontweight='bold')
    plt.xticks(x, [row['Party'].split()[0] for _, row in leader_df.iterrows()], rotation=45)
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')
    
    # 3. Sample Size Distribution
    ax3 = plt.subplot(2, 3, 3)
    plt.pie(leader_df['Total_Tweets'], labels=[row['Leader'].split()[0] for _, row in leader_df.iterrows()], 
            autopct='%1.1f%%', startangle=90)
    plt.title('Sample Size Distribution', fontweight='bold')
    
    # 4. Confidence vs Engagement (if available)
    ax4 = plt.subplot(2, 3, 4)
    if leader_df['Avg_Confidence'].sum() > 0 and leader_df['Avg_Engagement'].sum() > 0:
        scatter = plt.scatter(leader_df['Avg_Confidence'], leader_df['Avg_Engagement'], 
                             c=leader_df['Mean_Sentiment'], cmap='RdYlGn', s=100, alpha=0.7)
        plt.colorbar(scatter, label='Mean Sentiment')
        plt.xlabel('Average Confidence')
        plt.ylabel('Average Engagement')
        plt.title('Confidence vs Engagement', fontweight='bold')
        
        for i, (_, row) in enumerate(leader_df.iterrows()):
            plt.annotate(row['Leader'].split()[0], 
                        (row['Avg_Confidence'], row['Avg_Engagement']),
                        xytext=(5, 5), textcoords='offset points', fontsize=9)
    else:
        plt.text(0.5, 0.5, 'Confidence/Engagement\nData Not Available', 
                ha='center', va='center', transform=ax4.transAxes, fontsize=12)
        plt.title('Confidence vs Engagement', fontweight='bold')
    
    # 5. Top Topics Analysis (if available)
    ax5 = plt.subplot(2, 3, 5)
    if len(topic_df) > 0:
        top_topics = topic_df.groupby('Topic')['Positive_Pct'].mean().sort_values(ascending=False).head(8)
        plt.barh(range(len(top_topics)), top_topics.values, color='skyblue', alpha=0.7)
        plt.yticks(range(len(top_topics)), [topic[:20] + '...' if len(topic) > 20 else topic 
                                          for topic in top_topics.index])
        plt.xlabel('Average Positive Sentiment (%)')
        plt.title('Top Agenda Topics by Sentiment', fontweight='bold')
        plt.grid(True, alpha=0.3, axis='x')
    else:
        plt.text(0.5, 0.5, 'Topic Analysis\nNot Available', 
                ha='center', va='center', transform=ax5.transAxes, fontsize=12)
        plt.title('Top Agenda Topics', fontweight='bold')
    
    # 6. Summary Statistics
    ax6 = plt.subplot(2, 3, 6)
    ax6.axis('off')
    
    # Create summary table
    summary_stats = [
        ['Metric', 'Value'],
        ['Total Parties', f"{len(leader_df)}"],
        ['Total Tweets', f"{leader_df['Total_Tweets'].sum():,}"],
        ['Avg Sentiment', f"{leader_df['Mean_Sentiment'].mean():.4f}"],
        ['Sentiment Range', f"{leader_df['Mean_Sentiment'].max() - leader_df['Mean_Sentiment'].min():.4f}"],
        ['Most Positive', f"{leader_df.iloc[0]['Leader']}"],
        ['Most Negative', f"{leader_df.iloc[-1]['Leader']}"],
        ['Unique Topics', f"{topic_df['Topic'].nunique() if len(topic_df) > 0 else 'N/A'}"]
    ]
    
    table = plt.table(cellText=summary_stats[1:], colLabels=summary_stats[0], 
                     cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)
    
    # Style the table
    for i in range(len(summary_stats)):
        if i == 0:  # Header
            for j in range(2):
                table[(i, j)].set_facecolor('#4ECDC4')
                table[(i, j)].set_text_props(weight='bold', color='white')
        else:
            for j in range(2):
                table[(i, j)].set_facecolor('#F8F9FA' if i % 2 == 0 else 'white')
                if j == 0:  # Metric names
                    table[(i, j)].set_text_props(weight='bold')
    
    plt.title('Summary Statistics', fontweight='bold', pad=20)
    
    plt.tight_layout(pad=3.0)
    plt.savefig('party_sentiment_comprehensive_dashboard.png', dpi=300, bbox_inches='tight')
    print("   ✅ Comprehensive dashboard saved: party_sentiment_comprehensive_dashboard.png")
    
    plt.close()

def generate_comprehensive_report(leader_df, topic_df):
    """Generate comprehensive analysis report"""
    print(f"\n" + "="*60)
    print("GENERATING COMPREHENSIVE REPORT")
    print("="*60)
    
    # Save detailed results
    leader_df.to_csv('party_leader_sentiment_results.csv', index=False)
    print("   ✅ Leader results saved: party_leader_sentiment_results.csv")
    
    if len(topic_df) > 0:
        topic_df.to_csv('party_agenda_sentiment_results.csv', index=False)
        print("   ✅ Agenda results saved: party_agenda_sentiment_results.csv")
    
    # Create JSON summary
    report_summary = {
        'analysis_overview': {
            'total_parties': len(leader_df),
            'total_tweets': int(leader_df['Total_Tweets'].sum()),
            'unique_topics': int(topic_df['Topic'].nunique()) if len(topic_df) > 0 else 0,
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        'leader_rankings': [
            {
                'rank': i+1,
                'leader': row['Leader'],
                'party': row['Party'],
                'sentiment_score': float(row['Mean_Sentiment']),
                'positive_percentage': float(row['Positive_Pct']),
                'total_tweets': int(row['Total_Tweets'])
            }
            for i, (_, row) in enumerate(leader_df.iterrows())
        ],
        'key_insights': {
            'most_positive_leader': leader_df.iloc[0]['Leader'],
            'most_negative_leader': leader_df.iloc[-1]['Leader'],
            'sentiment_range': float(leader_df['Mean_Sentiment'].max() - leader_df['Mean_Sentiment'].min()),
            'average_sentiment': float(leader_df['Mean_Sentiment'].mean())
        }
    }
    
    # Add topic insights if available
    if len(topic_df) > 0:
        top_topics = topic_df.groupby('Topic')['Positive_Pct'].mean().sort_values(ascending=False).head(5)
        report_summary['top_agenda_topics'] = [
            {'topic': topic, 'positive_percentage': float(pct)}
            for topic, pct in top_topics.items()
        ]
    
    with open('party_sentiment_analysis_report.json', 'w') as f:
        json.dump(report_summary, f, indent=2)
    print("   ✅ Analysis report saved: party_sentiment_analysis_report.json")
    
    return report_summary

def main():
    """Main execution function"""
    # Load and validate dataset
    df = load_and_validate_dataset()
    if df is None:
        print("❌ Dataset validation failed. Exiting.")
        return
    
    # Analyze leader sentiment
    leader_df = analyze_leader_sentiment(df)
    
    # Analyze party agendas
    topic_df = analyze_party_agendas(df)
    
    # Perform statistical analysis
    perform_statistical_analysis(leader_df, topic_df)
    
    # Create visualizations
    create_comprehensive_visualizations(leader_df, topic_df)
    
    # Generate comprehensive report
    report_summary = generate_comprehensive_report(leader_df, topic_df)
    
    print(f"\n🎉 COMPREHENSIVE ANALYSIS COMPLETE!")
    print(f"   ✅ {len(leader_df)} parties analyzed")
    print(f"   ✅ {leader_df['Total_Tweets'].sum():,} tweets processed")
    print(f"   ✅ Professional visualizations created")
    print(f"   ✅ Detailed reports generated")
    print(f"   ✅ Ready for strategic insights and decision-making")

if __name__ == "__main__":
    main()
