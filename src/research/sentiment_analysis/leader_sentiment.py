#!/usr/bin/env python3
"""
Comprehensive Party-wise Sentiment Analysis for UK Election 2024
Analyzing sentiment patterns for party leaders and party agendas
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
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
    print(f"Parties: {df['Party'].unique()}")
    print(f"Leaders: {df['Leader'].unique()}")
    print(f"Sentiment distribution: {df['Sentiment'].value_counts().to_dict()}")
    
    return df

def analyze_leader_sentiment(df):
    """Analyze sentiment patterns by party leader"""
    print("\n" + "="*60)
    print("PARTY LEADER SENTIMENT ANALYSIS")
    print("="*60)
    
    # Group by leader and calculate sentiment statistics
    leader_sentiment = df.groupby(['Party', 'Leader']).agg({
        'Sentiment_Numeric': ['mean', 'std', 'count'],
        'Sentiment_Label': lambda x: (x == 1).sum() / len(x) * 100,  # Positive %
        'Confidence': 'mean',
        'Engagement_Score': 'mean',
        'Seats_Won': 'mean',
        'Vote_Share_(%)': 'mean'
    }).round(3)
    
    # Flatten column names
    leader_sentiment.columns = ['Avg_Sentiment', 'Sentiment_Std', 'Tweet_Count', 
                               'Positive_Percentage', 'Avg_Confidence', 
                               'Avg_Engagement', 'Avg_Seats', 'Avg_Vote_Share']
    
    # Calculate sentiment categories using the string sentiment column
    sentiment_by_leader = df.groupby(['Party', 'Leader', 'Sentiment']).size().unstack(fill_value=0)
    
    # Ensure all sentiment columns exist
    for col in ['negative', 'neutral', 'positive']:
        if col not in sentiment_by_leader.columns:
            sentiment_by_leader[col] = 0
    
    # Reorder and rename columns
    sentiment_by_leader = sentiment_by_leader[['negative', 'neutral', 'positive']]
    sentiment_by_leader.columns = ['Negative', 'Neutral', 'Positive']
    sentiment_by_leader['Total'] = sentiment_by_leader.sum(axis=1)
    
    # Calculate percentages
    for col in ['Negative', 'Neutral', 'Positive']:
        sentiment_by_leader[f'{col}_Pct'] = (sentiment_by_leader[col] / sentiment_by_leader['Total'] * 100).round(2)
    
    return leader_sentiment, sentiment_by_leader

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
                'Sentiment': row['Sentiment_Numeric'],
                'Sentiment_Label': row['Sentiment_Label'],
                'Confidence': row['Confidence'],
                'Engagement_Score': row['Engagement_Score'],
                'Seats_Won': row['Seats_Won'],
                'Vote_Share_(%)': row['Vote_Share_(%)']
            })
    
    agenda_df = pd.DataFrame(agenda_data)
    
    # Analyze sentiment by party and agenda topic
    agenda_sentiment = agenda_df.groupby(['Party', 'Agenda_Topic']).agg({
        'Sentiment': ['mean', 'std', 'count'],
        'Sentiment_Label': lambda x: (x == 1).sum() / len(x) * 100,
        'Confidence': 'mean',
        'Engagement_Score': 'mean'
    }).round(3)
    
    agenda_sentiment.columns = ['Avg_Sentiment', 'Sentiment_Std', 'Tweet_Count',
                               'Positive_Percentage', 'Avg_Confidence', 'Avg_Engagement']
    
    return agenda_sentiment, agenda_df

def create_visualizations(df, leader_sentiment, sentiment_by_leader, agenda_sentiment, agenda_df):
    """Create comprehensive visualizations"""
    print("\nCreating visualizations...")
    
    # Set up the plotting area
    fig = plt.figure(figsize=(20, 24))
    
    # 1. Leader Sentiment Comparison
    plt.subplot(4, 2, 1)
    leader_avg = leader_sentiment.reset_index()
    sns.barplot(data=leader_avg, x='Avg_Sentiment', y='Leader', hue='Party')
    plt.title('Average Sentiment Score by Party Leader', fontsize=14, fontweight='bold')
    plt.xlabel('Average Sentiment Score')
    plt.axvline(x=0, color='red', linestyle='--', alpha=0.7)
    
    # 2. Sentiment Distribution by Leader
    plt.subplot(4, 2, 2)
    sentiment_pct = sentiment_by_leader[['Negative_Pct', 'Neutral_Pct', 'Positive_Pct']].reset_index()
    sentiment_pct_melted = sentiment_pct.melt(id_vars=['Party', 'Leader'], 
                                             var_name='Sentiment_Type', 
                                             value_name='Percentage')
    sentiment_pct_melted['Sentiment_Type'] = sentiment_pct_melted['Sentiment_Type'].str.replace('_Pct', '')
    
    sns.barplot(data=sentiment_pct_melted, x='Percentage', y='Leader', hue='Sentiment_Type')
    plt.title('Sentiment Distribution by Party Leader (%)', fontsize=14, fontweight='bold')
    plt.xlabel('Percentage')
    
    # 3. Engagement vs Sentiment by Leader
    plt.subplot(4, 2, 3)
    leader_engagement = leader_sentiment.reset_index()
    scatter = plt.scatter(leader_engagement['Avg_Sentiment'], 
                         leader_engagement['Avg_Engagement'],
                         s=leader_engagement['Tweet_Count']/50,
                         alpha=0.7, c=range(len(leader_engagement)), cmap='viridis')
    
    for i, row in leader_engagement.iterrows():
        plt.annotate(row['Leader'], (row['Avg_Sentiment'], row['Avg_Engagement']), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    plt.title('Engagement vs Sentiment by Leader\n(Bubble size = Tweet Count)', fontsize=14, fontweight='bold')
    plt.xlabel('Average Sentiment Score')
    plt.ylabel('Average Engagement Score')
    plt.axvline(x=0, color='red', linestyle='--', alpha=0.7)
    
    # 4. Party Agenda Sentiment Heatmap
    plt.subplot(4, 2, 4)
    agenda_pivot = agenda_sentiment.reset_index().pivot(index='Agenda_Topic', 
                                                       columns='Party', 
                                                       values='Avg_Sentiment')
    sns.heatmap(agenda_pivot, annot=True, cmap='RdYlBu_r', center=0, 
                fmt='.2f', cbar_kws={'label': 'Average Sentiment'})
    plt.title('Sentiment Heatmap: Party Agendas', fontsize=14, fontweight='bold')
    plt.ylabel('Policy Agenda Topics')
    plt.xticks(rotation=45)
    
    # 5. Top Positive Agenda Topics by Party
    plt.subplot(4, 2, 5)
    top_positive_agendas = agenda_sentiment.reset_index()
    top_positive_agendas = top_positive_agendas.nlargest(15, 'Positive_Percentage')
    
    sns.barplot(data=top_positive_agendas, y='Agenda_Topic', x='Positive_Percentage', hue='Party')
    plt.title('Top 15 Most Positively Received Agenda Topics', fontsize=14, fontweight='bold')
    plt.xlabel('Positive Sentiment Percentage')
    
    # 6. Sentiment Confidence by Party
    plt.subplot(4, 2, 6)
    confidence_by_party = df.groupby(['Party', 'Sentiment_Label'])['Confidence'].mean().unstack()
    confidence_by_party.columns = ['Negative_Conf', 'Neutral_Conf', 'Positive_Conf']
    confidence_by_party.plot(kind='bar', ax=plt.gca())
    plt.title('Sentiment Prediction Confidence by Party', fontsize=14, fontweight='bold')
    plt.ylabel('Average Confidence Score')
    plt.xticks(rotation=45)
    plt.legend(title='Sentiment Type')
    
    # 7. Vote Share vs Sentiment Performance
    plt.subplot(4, 2, 7)
    party_performance = df.groupby('Party').agg({
        'Vote_Share_(%)': 'mean',
        'Sentiment_Label': lambda x: (x == 1).sum() / len(x) * 100,
        'Engagement_Score': 'mean'
    }).reset_index()
    
    scatter = plt.scatter(party_performance['Sentiment_Label'], 
                         party_performance['Vote_Share_(%)'],
                         s=party_performance['Engagement_Score']/10,
                         alpha=0.7, c=range(len(party_performance)), cmap='plasma')
    
    for i, row in party_performance.iterrows():
        plt.annotate(row['Party'], (row['Sentiment_Label'], row['Vote_Share_(%)']), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    plt.title('Electoral Performance vs Positive Sentiment\n(Bubble size = Engagement)', 
              fontsize=14, fontweight='bold')
    plt.xlabel('Positive Sentiment Percentage')
    plt.ylabel('Average Vote Share (%)')
    
    # 8. Agenda Topic Frequency by Party
    plt.subplot(4, 2, 8)
    agenda_counts = agenda_df.groupby(['Party', 'Agenda_Topic']).size().reset_index(name='Count')
    top_agendas = agenda_counts.nlargest(20, 'Count')
    
    sns.barplot(data=top_agendas, y='Agenda_Topic', x='Count', hue='Party')
    plt.title('Top 20 Most Discussed Agenda Topics by Party', fontsize=14, fontweight='bold')
    plt.xlabel('Number of Tweets')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/party_leader_sentiment_analysis.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_detailed_report(df, leader_sentiment, sentiment_by_leader, agenda_sentiment):
    """Generate a comprehensive analysis report"""
    print("\n" + "="*80)
    print("COMPREHENSIVE PARTY-WISE SENTIMENT ANALYSIS REPORT")
    print("="*80)
    
    # Overall statistics
    total_tweets = len(df)
    total_parties = df['Party'].nunique()
    total_leaders = df['Leader'].nunique()
    
    print(f"\n📊 DATASET OVERVIEW:")
    print(f"   • Total Tweets Analyzed: {total_tweets:,}")
    print(f"   • Political Parties: {total_parties}")
    print(f"   • Party Leaders: {total_leaders}")
    print(f"   • Analysis Period: 2024 UK Election")
    
    # Leader Performance Rankings
    print(f"\n🏆 PARTY LEADER SENTIMENT RANKINGS:")
    leader_rankings = leader_sentiment.sort_values('Avg_Sentiment', ascending=False)
    
    for i, (idx, row) in enumerate(leader_rankings.iterrows(), 1):
        party, leader = idx
        sentiment_desc = "Positive" if row['Avg_Sentiment'] > 0.1 else "Negative" if row['Avg_Sentiment'] < -0.1 else "Neutral"
        print(f"   {i}. {leader} ({party})")
        print(f"      └─ Avg Sentiment: {row['Avg_Sentiment']:.3f} ({sentiment_desc})")
        print(f"      └─ Positive Rate: {row['Positive_Percentage']:.1f}%")
        print(f"      └─ Tweet Volume: {row['Tweet_Count']:,}")
        print(f"      └─ Avg Engagement: {row['Avg_Engagement']:.1f}")
    
    # Party Agenda Analysis
    print(f"\n📋 TOP PERFORMING PARTY AGENDAS:")
    top_agendas = agenda_sentiment.sort_values('Positive_Percentage', ascending=False).head(10)
    
    for i, (idx, row) in enumerate(top_agendas.iterrows(), 1):
        party, agenda = idx
        print(f"   {i}. {agenda} ({party})")
        print(f"      └─ Positive Rate: {row['Positive_Percentage']:.1f}%")
        print(f"      └─ Avg Sentiment: {row['Avg_Sentiment']:.3f}")
        print(f"      └─ Tweet Count: {row['Tweet_Count']:,}")
    
    # Key Insights
    print(f"\n🔍 KEY INSIGHTS:")
    
    # Most positive leader
    best_leader_idx = leader_sentiment['Avg_Sentiment'].idxmax()
    best_leader_party, best_leader_name = best_leader_idx
    best_sentiment = leader_sentiment.loc[best_leader_idx, 'Avg_Sentiment']
    
    # Most negative leader
    worst_leader_idx = leader_sentiment['Avg_Sentiment'].idxmin()
    worst_leader_party, worst_leader_name = worst_leader_idx
    worst_sentiment = leader_sentiment.loc[worst_leader_idx, 'Avg_Sentiment']
    
    print(f"   • Most Positive Leader: {best_leader_name} ({best_leader_party}) - {best_sentiment:.3f}")
    print(f"   • Most Negative Leader: {worst_leader_name} ({worst_leader_party}) - {worst_sentiment:.3f}")
    
    # Sentiment spread
    sentiment_range = best_sentiment - worst_sentiment
    print(f"   • Sentiment Range: {sentiment_range:.3f} (High polarization)" if sentiment_range > 0.5 else f"   • Sentiment Range: {sentiment_range:.3f} (Moderate polarization)")
    
    # Engagement correlation
    correlation = leader_sentiment['Avg_Sentiment'].corr(leader_sentiment['Avg_Engagement'])
    print(f"   • Sentiment-Engagement Correlation: {correlation:.3f}")
    
    # Vote share correlation
    correlation_votes = leader_sentiment['Avg_Sentiment'].corr(leader_sentiment['Avg_Vote_Share'])
    print(f"   • Sentiment-Vote Share Correlation: {correlation_votes:.3f}")
    
    print(f"\n💡 STRATEGIC RECOMMENDATIONS:")
    print(f"   • Leaders with negative sentiment should focus on positive messaging")
    print(f"   • High-engagement topics should be prioritized in campaigns")
    print(f"   • Sentiment analysis can predict electoral performance trends")
    print(f"   • Party agendas with positive reception should be emphasized")
    
    return {
        'leader_rankings': leader_rankings,
        'top_agendas': top_agendas,
        'correlations': {
            'sentiment_engagement': correlation,
            'sentiment_votes': correlation_votes
        }
    }

def save_results_to_csv(leader_sentiment, sentiment_by_leader, agenda_sentiment):
    """Save analysis results to CSV files"""
    print("\nSaving results to CSV files...")
    
    # Save leader sentiment analysis
    leader_sentiment.to_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis.csv')
    sentiment_by_leader.to_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_distribution.csv')
    agenda_sentiment.to_csv('/Users/evertondennis/Desktop/W 2/party_agenda_sentiment_analysis.csv')
    
    print("✅ Results saved:")
    print("   • leader_sentiment_analysis.csv")
    print("   • leader_sentiment_distribution.csv") 
    print("   • party_agenda_sentiment_analysis.csv")

def main():
    """Main analysis function"""
    # Load data
    df = load_and_prepare_data('/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv')
    
    # Perform analyses
    leader_sentiment, sentiment_by_leader = analyze_leader_sentiment(df)
    agenda_sentiment, agenda_df = analyze_party_agenda_sentiment(df)
    
    # Create visualizations
    create_visualizations(df, leader_sentiment, sentiment_by_leader, agenda_sentiment, agenda_df)
    
    # Generate report
    insights = generate_detailed_report(df, leader_sentiment, sentiment_by_leader, agenda_sentiment)
    
    # Save results
    save_results_to_csv(leader_sentiment, sentiment_by_leader, agenda_sentiment)
    
    print(f"\n🎉 ANALYSIS COMPLETE!")
    print(f"Check the generated files and visualizations for detailed insights.")

if __name__ == "__main__":
    main()
