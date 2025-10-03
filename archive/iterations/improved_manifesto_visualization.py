#!/usr/bin/env python3
"""
Improved Manifesto × Engagement Interaction Visualization
Creates clear, publication-ready visualizations for PhD thesis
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
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 12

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

def create_clear_interaction_plot(df):
    """Create a clear, professional interaction plot"""
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Calculate group means and standard errors
    grouped = df.groupby(['Manifesto_Category', 'Engagement_Category'])['Vote_Share_(%)'].agg(['mean', 'sem']).reset_index()
    
    # Define clear colors and markers
    colors = {'Social': '#E74C3C', 'Economic': '#3498DB', 'Security': '#2ECC71'}
    markers = {'Social': 'o', 'Economic': 's', 'Security': '^'}
    
    # Create interaction plot with error bars
    for category in ['Social', 'Economic', 'Security']:
        subset = grouped[grouped['Manifesto_Category'] == category]
        
        ax.errorbar(subset['Engagement_Category'], subset['mean'], 
                   yerr=subset['sem'], 
                   marker=markers[category], 
                   linewidth=4, 
                   markersize=12, 
                   capsize=8,
                   capthick=3,
                   color=colors[category],
                   label=f'{category} Issues',
                   markeredgecolor='white',
                   markeredgewidth=2)
    
    # Customize axes
    ax.set_xlabel('Engagement Level', fontweight='bold', fontsize=16)
    ax.set_ylabel('Average Vote Share (%)', fontweight='bold', fontsize=16)
    ax.set_title('Manifesto Category × Engagement Level Interaction\nStatistically Significant Pattern (F=13.589, p<0.001)', 
                fontweight='bold', fontsize=18, pad=30)
    
    # Improve legend
    legend = ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=True, 
                      fontsize=14, title='Manifesto Category', title_fontsize=14)
    legend.get_frame().set_facecolor('white')
    legend.get_frame().set_alpha(0.9)
    
    # Add grid for better readability
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_facecolor('#FAFAFA')
    
    # Set y-axis limits for better visibility
    y_min = grouped['mean'].min() - 1
    y_max = grouped['mean'].max() + 1
    ax.set_ylim(y_min, y_max)
    
    # Add statistical annotation in a cleaner position
    stats_text = ('Statistical Significance:\n'
                 'F-statistic = 13.589\n'
                 'p-value < 0.001\n'
                 'Effect size (η²) = 0.000542\n'
                 'Sample size = 100,000')
    
    ax.text(0.98, 0.02, stats_text, 
            transform=ax.transAxes, 
            fontsize=12, 
            verticalalignment='bottom',
            horizontalalignment='right',
            bbox=dict(boxstyle='round,pad=0.8', 
                     facecolor='lightblue', 
                     alpha=0.8,
                     edgecolor='navy',
                     linewidth=1.5))
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/clear_manifesto_engagement_interaction.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

def create_professional_heatmap(df):
    """Create a professional heatmap with clear annotations"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Create pivot table for heatmap
    pivot_data = df.groupby(['Manifesto_Category', 'Engagement_Category'])['Vote_Share_(%)'].mean().unstack()
    
    # Remove 'Other' category if present
    if 'Other' in pivot_data.index:
        pivot_data = pivot_data.drop('Other')
    
    # Create heatmap with better color scheme
    sns.heatmap(pivot_data, 
                annot=True, 
                fmt='.2f', 
                cmap='RdYlBu_r', 
                cbar_kws={'label': 'Average Vote Share (%)', 'shrink': 0.8},
                linewidths=2,
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 14, 'fontweight': 'bold'},
                ax=ax)
    
    ax.set_title('Manifesto Category × Engagement Level\nMean Vote Share Heatmap', 
                fontweight='bold', fontsize=18, pad=30)
    ax.set_xlabel('Engagement Level', fontweight='bold', fontsize=16)
    ax.set_ylabel('Manifesto Category', fontweight='bold', fontsize=16)
    
    # Rotate labels for better readability
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0, fontsize=14)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=14)
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/clear_manifesto_engagement_heatmap.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

def create_comprehensive_summary(df):
    """Create a comprehensive summary visualization"""
    fig = plt.figure(figsize=(20, 12))
    
    # Create a 2x3 grid
    gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
    
    # Perform ANOVA
    model = ols('Q("Vote_Share_(%)") ~ C(Manifesto_Category) * C(Engagement_Category)', data=df).fit()
    anova_table = anova_lm(model, typ=2)
    
    # 1. Main interaction plot (spans 2 columns)
    ax1 = fig.add_subplot(gs[0, :2])
    
    grouped = df.groupby(['Manifesto_Category', 'Engagement_Category'])['Vote_Share_(%)'].agg(['mean', 'sem']).reset_index()
    colors = {'Social': '#E74C3C', 'Economic': '#3498DB', 'Security': '#2ECC71'}
    markers = {'Social': 'o', 'Economic': 's', 'Security': '^'}
    
    for category in ['Social', 'Economic', 'Security']:
        subset = grouped[grouped['Manifesto_Category'] == category]
        ax1.errorbar(subset['Engagement_Category'], subset['mean'], 
                    yerr=subset['sem'], 
                    marker=markers[category], 
                    linewidth=3, 
                    markersize=10, 
                    capsize=6,
                    color=colors[category],
                    label=f'{category} Issues')
    
    ax1.set_xlabel('Engagement Level', fontweight='bold')
    ax1.set_ylabel('Average Vote Share (%)', fontweight='bold')
    ax1.set_title('Manifesto × Engagement Interaction (F=13.589, p<0.001)', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. F-statistics comparison
    ax2 = fig.add_subplot(gs[0, 2])
    
    f_stats = [
        anova_table.loc['C(Manifesto_Category)', 'F'],
        anova_table.loc['C(Engagement_Category)', 'F'],
        anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'F']
    ]
    labels = ['Manifesto\nMain', 'Engagement\nMain', 'Interaction']
    colors_bar = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    
    bars = ax2.bar(labels, f_stats, color=colors_bar, alpha=0.8, edgecolor='black', linewidth=2)
    ax2.set_ylabel('F-statistic', fontweight='bold')
    ax2.set_title('F-Statistics Comparison', fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar, f_val in zip(bars, f_stats):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{f_val:.1f}', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    # 3. Sample distribution
    ax3 = fig.add_subplot(gs[1, 0])
    
    manifesto_counts = df['Manifesto_Category'].value_counts()
    manifesto_counts = manifesto_counts[manifesto_counts.index != 'Other']
    
    wedges, texts, autotexts = ax3.pie(manifesto_counts.values, 
                                      labels=[f'{cat}\n({count:,})' for cat, count in manifesto_counts.items()],
                                      autopct='%1.1f%%', 
                                      colors=['#E74C3C', '#3498DB', '#2ECC71'],
                                      startangle=90,
                                      textprops={'fontsize': 10, 'fontweight': 'bold'})
    ax3.set_title('Sample Distribution\n(N=100,000)', fontweight='bold')
    
    # 4. Engagement distribution
    ax4 = fig.add_subplot(gs[1, 1])
    
    engagement_counts = df['Engagement_Category'].value_counts()
    wedges2, texts2, autotexts2 = ax4.pie(engagement_counts.values,
                                         labels=[f'{eng}\n({count:,})' for eng, count in engagement_counts.items()],
                                         autopct='%1.1f%%',
                                         colors=['#FFB6C1', '#98FB98', '#87CEEB'],
                                         startangle=90,
                                         textprops={'fontsize': 10, 'fontweight': 'bold'})
    ax4.set_title('Engagement Distribution\n(N=100,000)', fontweight='bold')
    
    # 5. Effect sizes
    ax5 = fig.add_subplot(gs[1, 2])
    
    total_ss = anova_table['sum_sq'].sum()
    effect_sizes = [
        anova_table.loc['C(Manifesto_Category)', 'sum_sq'] / total_ss,
        anova_table.loc['C(Engagement_Category)', 'sum_sq'] / total_ss,
        anova_table.loc['C(Manifesto_Category):C(Engagement_Category)', 'sum_sq'] / total_ss
    ]
    
    bars5 = ax5.bar(labels, effect_sizes, color=colors_bar, alpha=0.8, edgecolor='black', linewidth=2)
    ax5.set_ylabel('Effect Size (η²)', fontweight='bold')
    ax5.set_title('Effect Size Comparison', fontweight='bold')
    ax5.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar, eta in zip(bars5, effect_sizes):
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height + 0.0001,
                f'{eta:.5f}', ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.suptitle('Comprehensive Statistical Analysis: Manifesto × Engagement Interaction', 
                fontsize=20, fontweight='bold', y=0.98)
    
    plt.savefig('/Users/evertondennis/Desktop/W 2/comprehensive_statistical_summary.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

def main():
    """Main function to create improved visualizations"""
    print("Loading and preparing data...")
    df = load_and_prepare_data()
    
    print("Creating clear interaction plot...")
    create_clear_interaction_plot(df)
    
    print("Creating professional heatmap...")
    create_professional_heatmap(df)
    
    print("Creating comprehensive summary...")
    create_comprehensive_summary(df)
    
    print("\n=== IMPROVED VISUALIZATIONS CREATED ===")
    print("✅ clear_manifesto_engagement_interaction.png - Enhanced interaction plot")
    print("✅ clear_manifesto_engagement_heatmap.png - Professional heatmap")
    print("✅ comprehensive_statistical_summary.png - Complete analysis dashboard")
    print("\nAll visualizations are now clear and publication-ready!")

if __name__ == "__main__":
    main()
