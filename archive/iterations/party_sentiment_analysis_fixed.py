#!/usr/bin/env python3
"""
Comprehensive Party-wise Sentiment Analysis for UK Election 2024
Analyzing sentiment patterns for party leaders and party agendas
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('default')
sns.set_palette("husl")

def load_and_prepare_data(file_path):
    """Load and prepare the UK Election dataset"""
    print("Loading UK Election 2024 dataset...")
    df = pd.read_csv(file_path)
    
    # Convert sentiment strings to numeric values for analysis
    sentiment_mapping = {'negative': -1, 'neutral': 0, 'positive': 1}
    df['Sentiment_Numeric'] = df['Sentiment'].map(sentiment_mapping)
    
    # Ensure numeric columns are properly typed
    numeric_columns = ['Confidence', 'Seats_Won', 'Vote_Share_(%)', 'Engagement_Score', 'Sentiment_Label']
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print(f"Dataset loaded: {len(df):,} records")
    print(f"Parties: {df['Party'].nunique()}")
    print(f"Leaders: {df['Leader'].nunique()}")
    print(f"Sentiment distribution: {df['Sentiment'].value_counts().to_dict()}")
    
    return df

def analyze_leader_sentiment(df):
    """Analyze sentiment patterns by party leader"""
    print("\n" + "="*60)
    print("PARTY LEADER SENTIMENT ANALYSIS")
    print("="*60)
    
    # Basic statistics by leader
    leader_stats = df.groupby(['Party', 'Leader']).agg({
        'Sentiment_Numeric': ['mean', 'std', 'count'],
        'Confidence': 'mean',
        'Engagement_Score': 'mean',
        'Seats_Won': 'mean',
        'Vote_Share_(%)': 'mean'
    }).round(3)
    
    # Flatten column names
    leader_stats.columns = ['Avg_Sentiment', 'Sentiment_Std', 'Tweet_Count', 
                           'Avg_Confidence', 'Avg_Engagement', 'Avg_Seats', 'Avg_Vote_Share']
    
    # Calculate sentiment distribution percentages
    sentiment_dist = []
    for (party, leader), group in df.groupby(['Party', 'Leader']):
        sentiment_counts = group['Sentiment'].value_counts()
        total = len(group)
        
        sentiment_dist.append({
            'Party': party,
            'Leader': leader,
            'Negative_Count': sentiment_counts.get('negative', 0),
            'Neutral_Count': sentiment_counts.get('neutral', 0),
            'Positive_Count': sentiment_counts.get('positive', 0),
            'Negative_Pct': (sentiment_counts.get('negative', 0) / total * 100),
            'Neutral_Pct': (sentiment_counts.get('neutral', 0) / total * 100),
            'Positive_Pct': (sentiment_counts.get('positive', 0) / total * 100),
            'Total': total
        })
    
    sentiment_df = pd.DataFrame(sentiment_dist)
    
    return leader_stats, sentiment_df

def analyze_party_agenda_sentiment(df):
    """Analyze sentiment patterns by party agenda topics"""
    print("\n" + "="*60)
    print("PARTY AGENDA SENTIMENT ANALYSIS")
    print("="*60)
    
    # Expand party agendas into individual topics
    agenda_data = []
    for _, row in df.iterrows():
        agendas = [agenda.strip() for agenda in row['Party_Agendas'].split(',')]
        for agenda in agendas:
            agenda_data.append({
                'Party': row['Party'],
                'Leader': row['Leader'],
                'Agenda_Topic': agenda,
                'Sentiment': row['Sentiment'],
                'Sentiment_Numeric': row['Sentiment_Numeric'],
                'Confidence': row['Confidence'],
                'Engagement_Score': row['Engagement_Score']
            })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    # Analyze sentiment by party and agenda topic
    agenda_stats = agenda_df.groupby(['Party', 'Agenda_Topic']).agg({
        'Sentiment_Numeric': ['mean', 'std', 'count'],
        'Confidence': 'mean',
        'Engagement_Score': 'mean'
    }).round(3)
    
    agenda_stats.columns = ['Avg_Sentiment', 'Sentiment_Std', 'Tweet_Count',
                           'Avg_Confidence', 'Avg_Engagement']
    
    # Calculate positive percentage for each agenda
    agenda_positive = []
    for (party, agenda), group in agenda_df.groupby(['Party', 'Agenda_Topic']):
        positive_pct = (group['Sentiment'] == 'positive').sum() / len(group) * 100
        agenda_positive.append({
            'Party': party,
            'Agenda_Topic': agenda,
            'Positive_Percentage': positive_pct
        })
    
    agenda_positive_df = pd.DataFrame(agenda_positive)
    
    return agenda_stats, agenda_df, agenda_positive_df

def create_comprehensive_visualizations(df, leader_stats, sentiment_df, agenda_stats, agenda_positive_df):
    """Create comprehensive visualizations"""
    print("\nCreating comprehensive visualizations...")
    
    # Create figure with subplots
    fig, axes = plt.subplots(3, 2, figsize=(20, 18))
    fig.suptitle('UK Election 2024: Comprehensive Party-wise Sentiment Analysis', fontsize=16, fontweight='bold')
    
    # 1. Average Sentiment by Leader
    ax1 = axes[0, 0]
    leader_data = leader_stats.reset_index()
    sns.barplot(data=leader_data, y='Leader', x='Avg_Sentiment', hue='Party', ax=ax1)
    ax1.set_title('Average Sentiment Score by Party Leader', fontweight='bold')
    ax1.axvline(x=0, color='red', linestyle='--', alpha=0.7)
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # 2. Sentiment Distribution by Leader
    ax2 = axes[0, 1]
    sentiment_melted = sentiment_df.melt(id_vars=['Party', 'Leader'], 
                                        value_vars=['Negative_Pct', 'Neutral_Pct', 'Positive_Pct'],
                                        var_name='Sentiment_Type', value_name='Percentage')
    sentiment_melted['Sentiment_Type'] = sentiment_melted['Sentiment_Type'].str.replace('_Pct', '')
    
    sns.barplot(data=sentiment_melted, y='Leader', x='Percentage', hue='Sentiment_Type', ax=ax2)
    ax2.set_title('Sentiment Distribution by Leader (%)', fontweight='bold')
    
    # 3. Engagement vs Sentiment by Leader
    ax3 = axes[1, 0]
    scatter_data = leader_data.copy()
    scatter = ax3.scatter(scatter_data['Avg_Sentiment'], scatter_data['Avg_Engagement'],
                         s=scatter_data['Tweet_Count']/100, alpha=0.7, 
                         c=range(len(scatter_data)), cmap='viridis')
    
    for i, row in scatter_data.iterrows():
        ax3.annotate(row['Leader'], (row['Avg_Sentiment'], row['Avg_Engagement']), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    ax3.set_title('Engagement vs Sentiment by Leader\n(Bubble size = Tweet Count)', fontweight='bold')
    ax3.set_xlabel('Average Sentiment Score')
    ax3.set_ylabel('Average Engagement Score')
    ax3.axvline(x=0, color='red', linestyle='--', alpha=0.7)
    
    # 4. Top Positive Agenda Topics
    ax4 = axes[1, 1]
    top_agendas = agenda_positive_df.nlargest(15, 'Positive_Percentage')
    sns.barplot(data=top_agendas, y='Agenda_Topic', x='Positive_Percentage', hue='Party', ax=ax4)
    ax4.set_title('Top 15 Most Positively Received Agenda Topics', fontweight='bold')
    ax4.set_xlabel('Positive Sentiment Percentage')
    
    # 5. Party Performance Overview
    ax5 = axes[2, 0]
    party_overview = df.groupby('Party').agg({
        'Vote_Share_(%)': 'mean',
        'Sentiment_Numeric': 'mean',
        'Engagement_Score': 'mean'
    }).reset_index()
    
    bars = ax5.bar(party_overview['Party'], party_overview['Vote_Share_(%)'], 
                   color=['red' if x < 0 else 'green' for x in party_overview['Sentiment_Numeric']])
    ax5.set_title('Vote Share by Party\n(Color indicates avg sentiment: Red=Negative, Green=Positive)', fontweight='bold')
    ax5.set_ylabel('Average Vote Share (%)')
    ax5.tick_params(axis='x', rotation=45)
    
    # 6. Sentiment vs Electoral Performance
    ax6 = axes[2, 1]
    positive_sentiment_pct = []
    for party in df['Party'].unique():
        party_data = df[df['Party'] == party]
        pos_pct = (party_data['Sentiment'] == 'positive').sum() / len(party_data) * 100
        vote_share = party_data['Vote_Share_(%)'].mean()
        engagement = party_data['Engagement_Score'].mean()
        
        positive_sentiment_pct.append({
            'Party': party,
            'Positive_Sentiment_Pct': pos_pct,
            'Vote_Share': vote_share,
            'Engagement': engagement
        })
    
    perf_df = pd.DataFrame(positive_sentiment_pct)
    scatter2 = ax6.scatter(perf_df['Positive_Sentiment_Pct'], perf_df['Vote_Share'],
                          s=perf_df['Engagement']/20, alpha=0.7, 
                          c=range(len(perf_df)), cmap='plasma')
    
    for i, row in perf_df.iterrows():
        ax6.annotate(row['Party'], (row['Positive_Sentiment_Pct'], row['Vote_Share']), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    ax6.set_title('Electoral Performance vs Positive Sentiment\n(Bubble size = Engagement)', fontweight='bold')
    ax6.set_xlabel('Positive Sentiment Percentage')
    ax6.set_ylabel('Average Vote Share (%)')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/comprehensive_party_sentiment_analysis.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_detailed_report(df, leader_stats, sentiment_df, agenda_positive_df):
    """Generate comprehensive analysis report"""
    print("\n" + "="*80)
    print("COMPREHENSIVE PARTY-WISE SENTIMENT ANALYSIS REPORT")
    print("="*80)
    
    # Dataset overview
    print(f"\n📊 DATASET OVERVIEW:")
    print(f"   • Total Tweets: {len(df):,}")
    print(f"   • Political Parties: {df['Party'].nunique()}")
    print(f"   • Party Leaders: {df['Leader'].nunique()}")
    
    # Leader rankings
    print(f"\n🏆 PARTY LEADER SENTIMENT RANKINGS:")
    leader_rankings = leader_stats.sort_values('Avg_Sentiment', ascending=False)
    
    for i, ((party, leader), row) in enumerate(leader_rankings.iterrows(), 1):
        sentiment_desc = "Positive" if row['Avg_Sentiment'] > 0.1 else "Negative" if row['Avg_Sentiment'] < -0.1 else "Neutral"
        
        # Get positive percentage from sentiment_df
        leader_sentiment_info = sentiment_df[(sentiment_df['Party'] == party) & (sentiment_df['Leader'] == leader)]
        pos_pct = leader_sentiment_info['Positive_Pct'].iloc[0] if not leader_sentiment_info.empty else 0
        
        print(f"   {i}. {leader} ({party})")
        print(f"      └─ Avg Sentiment: {row['Avg_Sentiment']:.3f} ({sentiment_desc})")
        print(f"      └─ Positive Rate: {pos_pct:.1f}%")
        print(f"      └─ Tweet Volume: {row['Tweet_Count']:,}")
        print(f"      └─ Avg Engagement: {row['Avg_Engagement']:.1f}")
    
    # Top agenda analysis
    print(f"\n📋 TOP PERFORMING PARTY AGENDAS:")
    top_agendas = agenda_positive_df.nlargest(10, 'Positive_Percentage')
    
    for i, (_, row) in enumerate(top_agendas.iterrows(), 1):
        print(f"   {i}. {row['Agenda_Topic']} ({row['Party']})")
        print(f"      └─ Positive Rate: {row['Positive_Percentage']:.1f}%")
    
    # Key insights
    print(f"\n🔍 KEY INSIGHTS:")
    best_leader = leader_rankings.index[0]
    worst_leader = leader_rankings.index[-1]
    
    print(f"   • Most Positive Leader: {best_leader[1]} ({best_leader[0]}) - {leader_rankings.iloc[0]['Avg_Sentiment']:.3f}")
    print(f"   • Most Negative Leader: {worst_leader[1]} ({worst_leader[0]}) - {leader_rankings.iloc[-1]['Avg_Sentiment']:.3f}")
    
    # Correlations
    correlation_engagement = leader_stats['Avg_Sentiment'].corr(leader_stats['Avg_Engagement'])
    correlation_votes = leader_stats['Avg_Sentiment'].corr(leader_stats['Avg_Vote_Share'])
    
    print(f"   • Sentiment-Engagement Correlation: {correlation_engagement:.3f}")
    print(f"   • Sentiment-Vote Share Correlation: {correlation_votes:.3f}")
    
    print(f"\n💡 STRATEGIC RECOMMENDATIONS:")
    print(f"   • Focus on high-engagement positive messaging")
    print(f"   • Emphasize successful agenda topics in campaigns")
    print(f"   • Monitor sentiment trends for early intervention")
    print(f"   • Leverage positive sentiment leaders for party promotion")

def save_results(leader_stats, sentiment_df, agenda_positive_df):
    """Save analysis results to CSV files"""
    print("\nSaving results to CSV files...")
    
    leader_stats.to_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    sentiment_df.to_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_distribution_results.csv', index=False)
    agenda_positive_df.to_csv('/Users/evertondennis/Desktop/W 2/agenda_sentiment_analysis_results.csv', index=False)
    
    print("✅ Results saved:")
    print("   • leader_sentiment_analysis_results.csv")
    print("   • leader_sentiment_distribution_results.csv") 
    print("   • agenda_sentiment_analysis_results.csv")

def main():
    """Main analysis function"""
    # Load data
    df = load_and_prepare_data('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    # Perform analyses
    leader_stats, sentiment_df = analyze_leader_sentiment(df)
    agenda_stats, agenda_df, agenda_positive_df = analyze_party_agenda_sentiment(df)
    
    # Create visualizations
    create_comprehensive_visualizations(df, leader_stats, sentiment_df, agenda_stats, agenda_positive_df)
    
    # Generate report
    generate_detailed_report(df, leader_stats, sentiment_df, agenda_positive_df)
    
    # Save results
    save_results(leader_stats, sentiment_df, agenda_positive_df)
    
    print(f"\n🎉 ANALYSIS COMPLETE!")
    print(f"Check the generated files and visualizations for detailed insights.")

if __name__ == "__main__":
    main()
