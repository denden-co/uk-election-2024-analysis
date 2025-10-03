#!/usr/bin/env python3
"""
LEADER VS AGENDA SENTIMENT COMPARATIVE ANALYSIS
===============================================
Comprehensive comparison between leader sentiment and agenda sentiment patterns
with statistical validation and actionable insights.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

def load_comprehensive_results():
    """Load the comprehensive analysis results"""
    print("📊 LOADING COMPREHENSIVE ANALYSIS RESULTS...")
    
    # Load leader results
    leader_df = pd.read_csv('comprehensive_leader_results.csv')
    print(f"   • Leader data: {len(leader_df)} records")
    
    # Load agenda results
    agenda_df = pd.read_csv('comprehensive_agenda_results.csv')
    print(f"   • Agenda data: {len(agenda_df)} records")
    
    return leader_df, agenda_df

def create_leader_agenda_comparison(leader_df, agenda_df):
    """Create detailed comparison between leader and agenda sentiment"""
    print("\n" + "="*60)
    print("LEADER VS AGENDA SENTIMENT COMPARISON")
    print("="*60)
    
    # Merge data for comparison
    comparison_data = []
    
    for _, leader_row in leader_df.iterrows():
        party = leader_row['Party']
        leader_name = leader_row['Leader']
        
        # Get agenda data for this party
        party_agendas = agenda_df[agenda_df['Party'] == party]
        
        if len(party_agendas) > 0:
            avg_agenda_sentiment = party_agendas['Mean_Sentiment'].mean()
            avg_agenda_positive = party_agendas['Positive_Pct'].mean()
            agenda_topics = len(party_agendas)
            
            comparison_data.append({
                'Party': party,
                'Leader': leader_name,
                'Leader_Sentiment': leader_row['Mean_Sentiment'],
                'Leader_Positive_Pct': leader_row['Positive_Pct'],
                'Agenda_Sentiment': avg_agenda_sentiment,
                'Agenda_Positive_Pct': avg_agenda_positive,
                'Sentiment_Difference': leader_row['Mean_Sentiment'] - avg_agenda_sentiment,
                'Positive_Difference': leader_row['Positive_Pct'] - avg_agenda_positive,
                'Agenda_Topics': agenda_topics,
                'Sample_Size': leader_row['Sample_Size'],
                'Engagement': leader_row['Avg_Engagement']
            })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    # Statistical analysis
    print("\n🔍 COMPARATIVE ANALYSIS RESULTS:")
    print(f"   • Parties analyzed: {len(comparison_df)}")
    
    # Correlation analysis
    sentiment_corr = stats.pearsonr(comparison_df['Leader_Sentiment'], 
                                   comparison_df['Agenda_Sentiment'])
    positive_corr = stats.pearsonr(comparison_df['Leader_Positive_Pct'], 
                                  comparison_df['Agenda_Positive_Pct'])
    
    print(f"\n📈 CORRELATION ANALYSIS:")
    print(f"   • Leader-Agenda Sentiment Correlation: r={sentiment_corr[0]:.3f}, p={sentiment_corr[1]:.3f}")
    print(f"   • Leader-Agenda Positive% Correlation: r={positive_corr[0]:.3f}, p={positive_corr[1]:.3f}")
    
    # Ranking comparison
    comparison_df['Leader_Rank'] = comparison_df['Leader_Sentiment'].rank(ascending=False)
    comparison_df['Agenda_Rank'] = comparison_df['Agenda_Sentiment'].rank(ascending=False)
    comparison_df['Rank_Difference'] = comparison_df['Leader_Rank'] - comparison_df['Agenda_Rank']
    
    print(f"\n🏆 RANKING COMPARISON:")
    for _, row in comparison_df.sort_values('Leader_Sentiment', ascending=False).iterrows():
        rank_change = "↑" if row['Rank_Difference'] < 0 else "↓" if row['Rank_Difference'] > 0 else "="
        print(f"   • {row['Leader']} ({row['Party']}):")
        print(f"     └─ Leader Rank: #{int(row['Leader_Rank'])} | Agenda Rank: #{int(row['Agenda_Rank'])} {rank_change}")
        print(f"     └─ Sentiment Gap: {row['Sentiment_Difference']:.3f}")
    
    return comparison_df

def analyze_sentiment_gaps(comparison_df):
    """Analyze sentiment gaps between leaders and agendas"""
    print(f"\n🔍 SENTIMENT GAP ANALYSIS:")
    
    # Identify largest gaps
    largest_positive_gap = comparison_df.loc[comparison_df['Sentiment_Difference'].idxmax()]
    largest_negative_gap = comparison_df.loc[comparison_df['Sentiment_Difference'].idxmin()]
    
    print(f"\n📊 LARGEST SENTIMENT GAPS:")
    print(f"   • Largest Positive Gap: {largest_positive_gap['Leader']} ({largest_positive_gap['Party']})")
    print(f"     └─ Gap: +{largest_positive_gap['Sentiment_Difference']:.3f} (Leader more positive than agenda)")
    print(f"   • Largest Negative Gap: {largest_negative_gap['Leader']} ({largest_negative_gap['Party']})")
    print(f"     └─ Gap: {largest_negative_gap['Sentiment_Difference']:.3f} (Leader less positive than agenda)")
    
    # Statistical significance of gaps
    gap_mean = comparison_df['Sentiment_Difference'].mean()
    gap_std = comparison_df['Sentiment_Difference'].std()
    
    print(f"\n📈 GAP STATISTICS:")
    print(f"   • Mean Gap: {gap_mean:.4f}")
    print(f"   • Standard Deviation: {gap_std:.4f}")
    print(f"   • Range: [{comparison_df['Sentiment_Difference'].min():.4f}, {comparison_df['Sentiment_Difference'].max():.4f}]")
    
    return comparison_df

def create_comprehensive_visualizations(comparison_df):
    """Create comprehensive visualizations"""
    print(f"\n🎨 CREATING COMPREHENSIVE VISUALIZATIONS...")
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with subplots - Fixed size to prevent memory issues
    fig = plt.figure(figsize=(16, 12))
    
    # 1. Leader vs Agenda Sentiment Scatter Plot
    ax1 = plt.subplot(2, 3, 1)
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    for i, (_, row) in enumerate(comparison_df.iterrows()):
        plt.scatter(row['Leader_Sentiment'], row['Agenda_Sentiment'], 
                   s=200, c=colors[i], alpha=0.7, edgecolors='black', linewidth=2)
        plt.annotate(row['Leader'].split()[0], 
                    (row['Leader_Sentiment'], row['Agenda_Sentiment']),
                    xytext=(5, 5), textcoords='offset points', fontsize=10, fontweight='bold')
    
    # Add diagonal line for perfect correlation
    min_val = min(comparison_df['Leader_Sentiment'].min(), comparison_df['Agenda_Sentiment'].min())
    max_val = max(comparison_df['Leader_Sentiment'].max(), comparison_df['Agenda_Sentiment'].max())
    plt.plot([min_val, max_val], [min_val, max_val], 'k--', alpha=0.5, linewidth=2)
    
    plt.xlabel('Leader Sentiment Score', fontsize=12, fontweight='bold')
    plt.ylabel('Agenda Sentiment Score', fontsize=12, fontweight='bold')
    plt.title('Leader vs Agenda Sentiment Correlation', fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3)
    
    # 2. Sentiment Gap Analysis
    ax2 = plt.subplot(2, 3, 2)
    bars = plt.barh(comparison_df['Leader'], comparison_df['Sentiment_Difference'], 
                    color=['red' if x < 0 else 'green' for x in comparison_df['Sentiment_Difference']], 
                    alpha=0.7, edgecolor='black', linewidth=1)
    
    plt.xlabel('Sentiment Gap (Leader - Agenda)', fontsize=12, fontweight='bold')
    plt.title('Leader-Agenda Sentiment Gaps', fontsize=14, fontweight='bold', pad=20)
    plt.axvline(x=0, color='black', linestyle='-', alpha=0.5)
    plt.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, comparison_df['Sentiment_Difference'])):
        plt.text(value + (0.001 if value >= 0 else -0.001), bar.get_y() + bar.get_height()/2, 
                f'{value:.3f}', ha='left' if value >= 0 else 'right', va='center', fontweight='bold')
    
    # 3. Positive Percentage Comparison
    ax3 = plt.subplot(2, 3, 3)
    x = np.arange(len(comparison_df))
    width = 0.35
    
    bars1 = plt.bar(x - width/2, comparison_df['Leader_Positive_Pct'], width, 
                   label='Leader', alpha=0.8, color='skyblue', edgecolor='black')
    bars2 = plt.bar(x + width/2, comparison_df['Agenda_Positive_Pct'], width, 
                   label='Agenda', alpha=0.8, color='lightcoral', edgecolor='black')
    
    plt.xlabel('Political Leaders', fontsize=12, fontweight='bold')
    plt.ylabel('Positive Sentiment (%)', fontsize=12, fontweight='bold')
    plt.title('Leader vs Agenda Positive Sentiment %', fontsize=14, fontweight='bold', pad=20)
    plt.xticks(x, [name.split()[0] for name in comparison_df['Leader']], rotation=45)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3, axis='y')
    
    # 4. Engagement vs Sentiment Gap
    ax4 = plt.subplot(2, 3, 4)
    scatter = plt.scatter(comparison_df['Sentiment_Difference'], comparison_df['Engagement'], 
                         s=comparison_df['Sample_Size']/100, c=colors[:len(comparison_df)], 
                         alpha=0.7, edgecolors='black', linewidth=2)
    
    for i, (_, row) in enumerate(comparison_df.iterrows()):
        plt.annotate(row['Leader'].split()[0], 
                    (row['Sentiment_Difference'], row['Engagement']),
                    xytext=(5, 5), textcoords='offset points', fontsize=10, fontweight='bold')
    
    plt.xlabel('Sentiment Gap (Leader - Agenda)', fontsize=12, fontweight='bold')
    plt.ylabel('Average Engagement Score', fontsize=12, fontweight='bold')
    plt.title('Sentiment Gap vs Engagement\n(Bubble size = Sample Size)', fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3)
    
    # 5. Ranking Comparison
    ax5 = plt.subplot(2, 3, 5)
    for i, (_, row) in enumerate(comparison_df.iterrows()):
        plt.plot([1, 2], [row['Leader_Rank'], row['Agenda_Rank']], 
                'o-', linewidth=3, markersize=10, color=colors[i], alpha=0.8)
        plt.text(0.95, row['Leader_Rank'], row['Leader'].split()[0], 
                ha='right', va='center', fontweight='bold', fontsize=10)
        plt.text(2.05, row['Agenda_Rank'], row['Leader'].split()[0], 
                ha='left', va='center', fontweight='bold', fontsize=10)
    
    plt.xlim(0.8, 2.2)
    plt.xticks([1, 2], ['Leader Ranking', 'Agenda Ranking'], fontsize=12, fontweight='bold')
    plt.ylabel('Ranking Position', fontsize=12, fontweight='bold')
    plt.title('Leader vs Agenda Sentiment Rankings', fontsize=14, fontweight='bold', pad=20)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='y')
    
    # 6. Summary Statistics Table
    ax6 = plt.subplot(2, 3, 6)
    ax6.axis('off')
    
    # Create summary statistics
    summary_stats = [
        ['Metric', 'Value'],
        ['Total Parties Analyzed', f"{len(comparison_df)}"],
        ['Avg Leader Sentiment', f"{comparison_df['Leader_Sentiment'].mean():.4f}"],
        ['Avg Agenda Sentiment', f"{comparison_df['Agenda_Sentiment'].mean():.4f}"],
        ['Avg Sentiment Gap', f"{comparison_df['Sentiment_Difference'].mean():.4f}"],
        ['Max Positive Gap', f"{comparison_df['Sentiment_Difference'].max():.4f}"],
        ['Max Negative Gap', f"{comparison_df['Sentiment_Difference'].min():.4f}"],
        ['Leader-Agenda Correlation', f"{stats.pearsonr(comparison_df['Leader_Sentiment'], comparison_df['Agenda_Sentiment'])[0]:.3f}"],
        ['Total Sample Size', f"{comparison_df['Sample_Size'].sum():,}"],
        ['Avg Engagement Score', f"{comparison_df['Engagement'].mean():.1f}"]
    ]
    
    table = plt.table(cellText=summary_stats[1:], colLabels=summary_stats[0], 
                     cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    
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
    
    plt.title('Summary Statistics', fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout(pad=3.0)
    plt.savefig('leader_vs_agenda_comprehensive_analysis.png', dpi=300, bbox_inches='tight')
    print("   ✅ Comprehensive visualization saved: leader_vs_agenda_comprehensive_analysis.png")
    
    return fig

def generate_actionable_insights(comparison_df):
    """Generate actionable insights and recommendations"""
    print(f"\n" + "="*80)
    print("ACTIONABLE INSIGHTS & STRATEGIC RECOMMENDATIONS")
    print("="*80)
    
    # Strategic insights
    print(f"\n🎯 KEY STRATEGIC INSIGHTS:")
    
    # 1. Alignment Analysis
    aligned_parties = comparison_df[abs(comparison_df['Sentiment_Difference']) < 0.01]
    misaligned_parties = comparison_df[abs(comparison_df['Sentiment_Difference']) >= 0.01]
    
    print(f"\n1. LEADER-AGENDA ALIGNMENT:")
    print(f"   • Well-Aligned Parties: {len(aligned_parties)}/{len(comparison_df)}")
    for _, party in aligned_parties.iterrows():
        print(f"     └─ {party['Leader']} ({party['Party']}): Gap = {party['Sentiment_Difference']:.4f}")
    
    print(f"   • Misaligned Parties: {len(misaligned_parties)}/{len(comparison_df)}")
    for _, party in misaligned_parties.iterrows():
        alignment_type = "Leader more positive" if party['Sentiment_Difference'] > 0 else "Agenda more positive"
        print(f"     └─ {party['Leader']} ({party['Party']}): Gap = {party['Sentiment_Difference']:.4f} ({alignment_type})")
    
    # 2. Performance Insights
    top_performer = comparison_df.loc[comparison_df['Leader_Sentiment'].idxmax()]
    bottom_performer = comparison_df.loc[comparison_df['Leader_Sentiment'].idxmin()]
    
    print(f"\n2. PERFORMANCE INSIGHTS:")
    print(f"   • Top Performer: {top_performer['Leader']} ({top_performer['Party']})")
    print(f"     └─ Leader Sentiment: {top_performer['Leader_Sentiment']:.4f}")
    print(f"     └─ Engagement: {top_performer['Engagement']:.1f}")
    print(f"   • Bottom Performer: {bottom_performer['Leader']} ({bottom_performer['Party']})")
    print(f"     └─ Leader Sentiment: {bottom_performer['Leader_Sentiment']:.4f}")
    print(f"     └─ Engagement: {bottom_performer['Engagement']:.1f}")
    
    # 3. Engagement Correlation
    engagement_corr = stats.pearsonr(comparison_df['Sentiment_Difference'], comparison_df['Engagement'])
    print(f"\n3. ENGAGEMENT CORRELATION:")
    print(f"   • Sentiment Gap vs Engagement: r={engagement_corr[0]:.3f}, p={engagement_corr[1]:.3f}")
    if engagement_corr[1] < 0.05:
        print(f"   • Significant relationship detected!")
    
    # Strategic Recommendations
    print(f"\n🚀 STRATEGIC RECOMMENDATIONS:")
    
    print(f"\n1. FOR MISALIGNED PARTIES:")
    for _, party in misaligned_parties.iterrows():
        if party['Sentiment_Difference'] > 0:
            print(f"   • {party['Party']}: Align agenda messaging with leader's positive perception")
        else:
            print(f"   • {party['Party']}: Leverage positive agenda themes to boost leader image")
    
    print(f"\n2. FOR CAMPAIGN OPTIMIZATION:")
    high_engagement = comparison_df[comparison_df['Engagement'] > comparison_df['Engagement'].median()]
    print(f"   • High Engagement Parties ({len(high_engagement)}):")
    for _, party in high_engagement.iterrows():
        print(f"     └─ {party['Party']}: Leverage {party['Engagement']:.1f} engagement score")
    
    print(f"\n3. FOR MESSAGE CONSISTENCY:")
    print(f"   • Focus on leader-agenda alignment for authentic messaging")
    print(f"   • Monitor sentiment gaps for early warning signals")
    print(f"   • Use engagement metrics to optimize content strategy")
    
    return comparison_df

def save_comprehensive_report(comparison_df):
    """Save comprehensive comparative analysis report"""
    print(f"\n💾 SAVING COMPREHENSIVE REPORT...")
    
    # Save detailed comparison data
    comparison_df.to_csv('leader_vs_agenda_comparison.csv', index=False)
    print("   ✅ Detailed comparison saved: leader_vs_agenda_comparison.csv")
    
    # Create summary report
    summary_stats = {
        'total_parties': len(comparison_df),
        'avg_leader_sentiment': comparison_df['Leader_Sentiment'].mean(),
        'avg_agenda_sentiment': comparison_df['Agenda_Sentiment'].mean(),
        'avg_sentiment_gap': comparison_df['Sentiment_Difference'].mean(),
        'max_positive_gap': comparison_df['Sentiment_Difference'].max(),
        'max_negative_gap': comparison_df['Sentiment_Difference'].min(),
        'leader_agenda_correlation': stats.pearsonr(comparison_df['Leader_Sentiment'], 
                                                   comparison_df['Agenda_Sentiment'])[0],
        'total_sample_size': comparison_df['Sample_Size'].sum(),
        'avg_engagement': comparison_df['Engagement'].mean()
    }
    
    # Save as JSON for easy integration
    import json
    with open('leader_vs_agenda_summary.json', 'w') as f:
        json.dump(summary_stats, f, indent=2)
    print("   ✅ Summary statistics saved: leader_vs_agenda_summary.json")

def main():
    """Main execution function"""
    print("="*80)
    print("LEADER VS AGENDA SENTIMENT COMPARATIVE ANALYSIS")
    print("="*80)
    
    # Load data
    leader_df, agenda_df = load_comprehensive_results()
    
    # Create comparison analysis
    comparison_df = create_leader_agenda_comparison(leader_df, agenda_df)
    
    # Analyze sentiment gaps
    comparison_df = analyze_sentiment_gaps(comparison_df)
    
    # Create visualizations
    create_comprehensive_visualizations(comparison_df)
    
    # Generate insights
    generate_actionable_insights(comparison_df)
    
    # Save comprehensive report
    save_comprehensive_report(comparison_df)
    
    print(f"\n🎉 COMPARATIVE ANALYSIS COMPLETE!")
    print(f"   ✅ {len(comparison_df)} parties analyzed")
    print(f"   ✅ Comprehensive visualizations created")
    print(f"   ✅ Strategic insights generated")
    print(f"   ✅ Reports saved for further analysis")

if __name__ == "__main__":
    main()
