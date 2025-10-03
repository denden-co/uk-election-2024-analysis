#!/usr/bin/env python3
"""
Manifesto × Engagement Interaction Visualization
Creates comprehensive visualizations for PhD thesis findings
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.stats.anova import anova_lm
from statsmodels.formula.api import ols
import warnings
warnings.filterwarnings('ignore')

# Set style for publication-quality plots
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

def load_and_prepare_data():
    """Load and prepare the dataset"""
    df = pd.read_csv('UK_Election_100K_Expanded copy.csv')
    
    # Apply manifesto categorization
    def categorize_manifesto(agenda_text):
        if pd.isna(agenda_text):
            return 'Other'
        
        agenda_lower = str(agenda_text).lower()
        
        if any(word in agenda_lower for word in ['immigration', 'defense', 'defence', 'security']):
            return 'Security'
        elif any(word in agenda_lower for word in ['economic', 'growth', 'infrastructure', 'taxation', 'tax', 'energy policy']):
            return 'Economic'
        elif any(word in agenda_lower for word in ['healthcare', 'education', 'housing', 'environment', 'social policy', 'public services', 'childcare']):
            return 'Social'
        else:
            return 'Other'

    df['Manifesto_Category'] = df['Party_Agendas'].apply(categorize_manifesto)
    df['Engagement_Category'] = pd.cut(df['Engagement_Score'], bins=3, labels=['Low', 'Medium', 'High'])
    
    return df

def create_interaction_plot(df):
    """Create interaction plot for Manifesto × Engagement"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Calculate group means
    grouped = df.groupby(['Manifesto_Category', 'Engagement_Category'])['Vote_Share_(%)'].mean().reset_index()
    
    # Create interaction plot
    for category in grouped['Manifesto_Category'].unique():
        if category != 'Other':  # Exclude 'Other' category
            subset = grouped[grouped['Manifesto_Category'] == category]
            ax.plot(subset['Engagement_Category'], subset['Vote_Share_(%)'], 
                   marker='o', linewidth=3, markersize=8, label=f'{category} Issues')
    
    ax.set_xlabel('Engagement Level', fontsize=14, fontweight='bold')
    ax.set_ylabel('Average Vote Share (%)', fontsize=14, fontweight='bold')
    ax.set_title('Manifesto × Engagement Interaction\n(F=13.589, p<0.001)', 
                fontsize=16, fontweight='bold', pad=20)
    ax.legend(fontsize=12, loc='upper left')
    ax.grid(True, alpha=0.3)
    
    # Add statistical annotation
    ax.text(0.02, 0.98, 'Highly Significant Interaction\nF=13.589, p<0.001\nη²=0.000542', 
            transform=ax.transAxes, fontsize=11, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/manifesto_engagement_interaction.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

def create_heatmap_visualization(df):
    """Create heatmap of mean vote shares"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create pivot table for heatmap
    pivot_data = df.groupby(['Manifesto_Category', 'Engagement_Category'])['Vote_Share_(%)'].mean().unstack()
    
    # Remove 'Other' category if present
    if 'Other' in pivot_data.index:
        pivot_data = pivot_data.drop('Other')
    
    # Create heatmap
    sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='RdYlBu_r', 
                cbar_kws={'label': 'Average Vote Share (%)'}, ax=ax)
    
    ax.set_title('Manifesto Category × Engagement Level\nMean Vote Share Heatmap', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Engagement Level', fontsize=12, fontweight='bold')
    ax.set_ylabel('Manifesto Category', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/manifesto_engagement_heatmap.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

def create_statistical_summary(df):
    """Create statistical summary visualization"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Perform ANOVA
    model = ols('Q("Vote_Share_(%)") ~ C(Manifesto_Category) * C(Engagement_Category)', data=df).fit()
    anova_table = anova_lm(model, typ=2)
    
    # 1. F-statistics comparison
    f_stats = [
        anova_table.loc['C(Manifesto_Category)', 'F'],
        anova_table.loc['C(Engagement_Category)', 'F'],
        anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'F']
    ]
    labels = ['Manifesto\nMain Effect', 'Engagement\nMain Effect', 'Manifesto ×\nEngagement\nInteraction']
    colors = ['lightcoral', 'lightgreen', 'lightblue']
    
    bars = ax1.bar(labels, f_stats, color=colors, alpha=0.8, edgecolor='black')
    ax1.set_ylabel('F-statistic', fontsize=12, fontweight='bold')
    ax1.set_title('ANOVA F-Statistics Comparison', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar, f_val in zip(bars, f_stats):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{f_val:.3f}', ha='center', va='bottom', fontweight='bold')
    
    # 2. P-values (log scale)
    p_values = [
        anova_table.loc['C(Manifesto_Category)', 'PR(>F)'],
        anova_table.loc['C(Engagement_Category)', 'PR(>F)'],
        anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'PR(>F)']
    ]
    
    # Handle very small p-values
    p_values_log = [-np.log10(max(p, 1e-15)) for p in p_values]
    
    bars2 = ax2.bar(labels, p_values_log, color=colors, alpha=0.8, edgecolor='black')
    ax2.set_ylabel('-log₁₀(p-value)', fontsize=12, fontweight='bold')
    ax2.set_title('Statistical Significance\n(Higher = More Significant)', fontsize=14, fontweight='bold')
    ax2.axhline(y=-np.log10(0.05), color='red', linestyle='--', label='p=0.05')
    ax2.axhline(y=-np.log10(0.001), color='darkred', linestyle='--', label='p=0.001')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')
    
    # 3. Sample size distribution
    sample_counts = df.groupby(['Manifesto_Category', 'Engagement_Category']).size().reset_index(name='count')
    sample_counts = sample_counts[sample_counts['Manifesto_Category'] != 'Other']
    
    pivot_counts = sample_counts.pivot(index='Manifesto_Category', columns='Engagement_Category', values='count')
    pivot_counts.plot(kind='bar', ax=ax3, color=['lightcoral', 'lightgreen', 'lightblue'])
    ax3.set_title('Sample Size Distribution', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Number of Observations', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Manifesto Category', fontsize=12, fontweight='bold')
    ax3.legend(title='Engagement Level')
    ax3.tick_params(axis='x', rotation=45)
    
    # 4. Effect sizes
    total_ss = anova_table['sum_sq'].sum()
    effect_sizes = [
        anova_table.loc['C(Manifesto_Category)', 'sum_sq'] / total_ss,
        anova_table.loc['C(Engagement_Category)', 'sum_sq'] / total_ss,
        anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'sum_sq'] / total_ss
    ]
    
    bars4 = ax4.bar(labels, effect_sizes, color=colors, alpha=0.8, edgecolor='black')
    ax4.set_ylabel('Effect Size (η²)', fontsize=12, fontweight='bold')
    ax4.set_title('Effect Size Comparison', fontsize=14, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar, eta in zip(bars4, effect_sizes):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.0001,
                f'{eta:.6f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/statistical_summary_visualization.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

def create_distribution_analysis(df):
    """Create distribution analysis visualization"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Manifesto category distribution
    manifesto_counts = df['Manifesto_Category'].value_counts()
    manifesto_counts = manifesto_counts[manifesto_counts.index != 'Other']
    
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    wedges, texts, autotexts = ax1.pie(manifesto_counts.values, labels=manifesto_counts.index, 
                                      autopct='%1.1f%%', colors=colors, startangle=90)
    ax1.set_title('Manifesto Category Distribution\n(N=100,000)', fontsize=14, fontweight='bold')
    
    # 2. Engagement category distribution
    engagement_counts = df['Engagement_Category'].value_counts()
    colors2 = ['#FFB6C1', '#98FB98', '#87CEEB']
    
    wedges2, texts2, autotexts2 = ax2.pie(engagement_counts.values, labels=engagement_counts.index,
                                         autopct='%1.1f%%', colors=colors2, startangle=90)
    ax2.set_title('Engagement Level Distribution\n(N=100,000)', fontsize=14, fontweight='bold')
    
    # 3. Vote share distribution by manifesto category
    df_filtered = df[df['Manifesto_Category'] != 'Other']
    
    for i, category in enumerate(['Social', 'Economic', 'Security']):
        data = df_filtered[df_filtered['Manifesto_Category'] == category]['Vote_Share_(%)']
        ax3.hist(data, alpha=0.6, label=f'{category} Issues', bins=30, color=colors[i])
    
    ax3.set_xlabel('Vote Share (%)', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax3.set_title('Vote Share Distribution by Manifesto Category', fontsize=14, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. Box plot of vote share by engagement and manifesto
    df_melted = df_filtered.copy()
    
    sns.boxplot(data=df_melted, x='Engagement_Category', y='Vote_Share_(%)', 
                hue='Manifesto_Category', ax=ax4)
    ax4.set_title('Vote Share by Engagement Level and Manifesto Category', fontsize=14, fontweight='bold')
    ax4.set_xlabel('Engagement Level', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Vote Share (%)', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/distribution_analysis.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

def main():
    """Main function to create all visualizations"""
    print("Loading and preparing data...")
    df = load_and_prepare_data()
    
    print("Creating interaction plot...")
    create_interaction_plot(df)
    
    print("Creating heatmap visualization...")
    create_heatmap_visualization(df)
    
    print("Creating statistical summary...")
    create_statistical_summary(df)
    
    print("Creating distribution analysis...")
    create_distribution_analysis(df)
    
    print("\n=== VISUALIZATION SUMMARY ===")
    print("✅ manifesto_engagement_interaction.png - Main interaction plot")
    print("✅ manifesto_engagement_heatmap.png - Heatmap of mean vote shares")
    print("✅ statistical_summary_visualization.png - F-statistics and effect sizes")
    print("✅ distribution_analysis.png - Data distributions and box plots")
    print("\nAll visualizations saved to W 2 folder!")
    
    # Print key statistics
    model = ols('Q("Vote_Share_(%)") ~ C(Manifesto_Category) * C(Engagement_Category)', data=df).fit()
    anova_table = anova_lm(model, typ=2)
    
    interaction_f = anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'F']
    interaction_p = anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'PR(>F)']
    
    print(f"\n=== KEY FINDINGS ===")
    print(f"Manifesto × Engagement Interaction: F={interaction_f:.3f}, p={interaction_p:.2e}")
    print(f"Sample Size: {len(df):,} observations")
    print(f"Effect Size: η²={anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'sum_sq'] / anova_table['sum_sq'].sum():.6f}")

if __name__ == "__main__":
    main()
