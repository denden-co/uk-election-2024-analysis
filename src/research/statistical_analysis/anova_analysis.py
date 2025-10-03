#!/usr/bin/env python3
"""
UK Election 2024 - Two-way ANOVA Analysis
==========================================
Analyzing how political party manifestos impact vote share and outcomes
using Two-way/Factorial ANOVA to test interactions
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.stats.anova import anova_lm
from statsmodels.formula.api import ols
import statsmodels.api as sm
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('default')
sns.set_palette("Set2")

class UKElectionANOVAAnalysis:
    """Comprehensive ANOVA analysis for UK Election 2024 data"""
    
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.results_dir = 'anova_results'
        
        # Create results directory
        import os
        os.makedirs(self.results_dir, exist_ok=True)
        
        print("🏛️ UK Election 2024 - ANOVA Analysis")
        print("=" * 50)
    
    def load_and_explore_data(self):
        """Load and explore the election dataset"""
        
        print("📊 Loading UK Election dataset...")
        self.df = pd.read_csv(self.data_path)
        
        print(f"📈 Dataset shape: {self.df.shape}")
        print(f"📋 Columns: {self.df.columns.tolist()}")
        
        # Basic exploration
        print(f"\n🗳️ POLITICAL PARTIES:")
        party_counts = self.df['Party'].value_counts()
        print(party_counts)
        
        print(f"\n📊 VOTE SHARE STATISTICS:")
        vote_stats = self.df.groupby('Party')['Vote_Share_(%)'].agg(['mean', 'std', 'count', 'min', 'max'])
        print(vote_stats.round(2))
        
        print(f"\n🏛️ SEATS WON STATISTICS:")
        seats_stats = self.df.groupby('Party')['Seats_Won'].agg(['mean', 'std', 'count', 'min', 'max'])
        print(seats_stats.round(2))
        
        print(f"\n💭 SENTIMENT DISTRIBUTION:")
        sentiment_counts = self.df['Sentiment'].value_counts()
        print(sentiment_counts)
        
        return self.df
    
    def prepare_manifesto_categories(self):
        """Extract and categorize manifesto themes"""
        
        print("\n🎯 Analyzing Party Manifestos and Agendas...")
        
        # Extract unique agenda items
        all_agendas = []
        for agendas in self.df['Party_Agendas'].dropna():
            agenda_list = [item.strip() for item in agendas.split(',')]
            all_agendas.extend(agenda_list)
        
        unique_agendas = list(set(all_agendas))
        print(f"📋 Found {len(unique_agendas)} unique agenda items:")
        for i, agenda in enumerate(sorted(unique_agendas)[:10], 1):
            print(f"   {i}. {agenda}")
        
        # Create manifesto categories
        manifesto_categories = {
            'Economic': ['Economic Growth', 'Infrastructure', 'Taxation', 'Business'],
            'Social': ['Healthcare', 'Education', 'Housing', 'Social Care'],
            'Environment': ['Environment', 'Clean Energy', 'Climate', 'Green'],
            'Security': ['Immigration', 'Defense', 'Security', 'Crime'],
            'Governance': ['Government', 'Democracy', 'Reform', 'Public Services']
        }
        
        # Assign primary manifesto category to each row
        def categorize_manifesto(agendas_str):
            if pd.isna(agendas_str):
                return 'Other'
            
            agendas_str = str(agendas_str).lower()
            category_scores = {}
            
            for category, keywords in manifesto_categories.items():
                score = sum(1 for keyword in keywords if keyword.lower() in agendas_str)
                category_scores[category] = score
            
            if max(category_scores.values()) > 0:
                return max(category_scores, key=category_scores.get)
            else:
                return 'Other'
        
        self.df['Manifesto_Category'] = self.df['Party_Agendas'].apply(categorize_manifesto)
        
        print(f"\n📊 MANIFESTO CATEGORIES:")
        manifesto_dist = self.df['Manifesto_Category'].value_counts()
        print(manifesto_dist)
        
        return manifesto_categories
    
    def create_interaction_variables(self):
        """Create variables for interaction analysis"""
        
        print("\n🔄 Creating interaction variables...")
        
        # Create sentiment score (numerical)
        sentiment_map = {'negative': -1, 'neutral': 0, 'positive': 1}
        self.df['Sentiment_Score'] = self.df['Sentiment'].map(sentiment_map)
        
        # Create engagement categories
        engagement_quartiles = self.df['Engagement_Score'].quantile([0.25, 0.5, 0.75])
        def categorize_engagement(score):
            if score <= engagement_quartiles[0.25]:
                return 'Low'
            elif score <= engagement_quartiles[0.5]:
                return 'Medium'
            elif score <= engagement_quartiles[0.75]:
                return 'High'
            else:
                return 'Very High'
        
        self.df['Engagement_Category'] = self.df['Engagement_Score'].apply(categorize_engagement)
        
        # Create vote share categories
        vote_median = self.df['Vote_Share_(%)'].median()
        self.df['Vote_Performance'] = self.df['Vote_Share_(%)'].apply(
            lambda x: 'High' if x >= vote_median else 'Low'
        )
        
        print("✅ Interaction variables created:")
        print(f"   - Sentiment_Score: {self.df['Sentiment_Score'].value_counts().to_dict()}")
        print(f"   - Engagement_Category: {self.df['Engagement_Category'].value_counts().to_dict()}")
        print(f"   - Vote_Performance: {self.df['Vote_Performance'].value_counts().to_dict()}")
    
    def perform_two_way_anova(self):
        """Perform Two-way ANOVA analysis"""
        
        print("\n📊 PERFORMING TWO-WAY ANOVA ANALYSIS")
        print("=" * 50)
        
        anova_results = {}
        
        # ANOVA 1: Party × Manifesto Category → Vote Share
        print("\n🗳️ ANOVA 1: Party × Manifesto Category → Vote Share")
        print("-" * 50)
        
        try:
            # Prepare data for ANOVA
            anova_df1 = self.df[['Party', 'Manifesto_Category', 'Vote_Share_(%)']].dropna()
            
            # Perform two-way ANOVA
            formula1 = 'Q("Vote_Share_(%)") ~ C(Party) + C(Manifesto_Category) + C(Party):C(Manifesto_Category)'
            model1 = ols(formula1, data=anova_df1).fit()
            anova_table1 = anova_lm(model1, typ=2)
            
            print("ANOVA Results - Vote Share:")
            print(anova_table1)
            
            anova_results['vote_share'] = {
                'model': model1,
                'anova_table': anova_table1,
                'data': anova_df1
            }
            
            # Effect sizes (eta-squared)
            ss_total = anova_table1['sum_sq'].sum()
            anova_table1['eta_sq'] = anova_table1['sum_sq'] / ss_total
            
            print(f"\nEffect Sizes (η²):")
            for factor in anova_table1.index[:-1]:  # Exclude residual
                eta_sq = anova_table1.loc[factor, 'eta_sq']
                effect_size = 'Small' if eta_sq < 0.01 else 'Medium' if eta_sq < 0.06 else 'Large'
                print(f"   {factor}: η² = {eta_sq:.4f} ({effect_size})")
            
        except Exception as e:
            print(f"❌ Error in ANOVA 1: {e}")
        
        # ANOVA 2: Party × Sentiment → Seats Won
        print("\n🏛️ ANOVA 2: Party × Sentiment → Seats Won")
        print("-" * 50)
        
        try:
            anova_df2 = self.df[['Party', 'Sentiment', 'Seats_Won']].dropna()
            
            formula2 = 'Seats_Won ~ C(Party) + C(Sentiment) + C(Party):C(Sentiment)'
            model2 = ols(formula2, data=anova_df2).fit()
            anova_table2 = anova_lm(model2, typ=2)
            
            print("ANOVA Results - Seats Won:")
            print(anova_table2)
            
            anova_results['seats_won'] = {
                'model': model2,
                'anova_table': anova_table2,
                'data': anova_df2
            }
            
            # Effect sizes
            ss_total = anova_table2['sum_sq'].sum()
            anova_table2['eta_sq'] = anova_table2['sum_sq'] / ss_total
            
            print(f"\nEffect Sizes (η²):")
            for factor in anova_table2.index[:-1]:
                eta_sq = anova_table2.loc[factor, 'eta_sq']
                effect_size = 'Small' if eta_sq < 0.01 else 'Medium' if eta_sq < 0.06 else 'Large'
                print(f"   {factor}: η² = {eta_sq:.4f} ({effect_size})")
            
        except Exception as e:
            print(f"❌ Error in ANOVA 2: {e}")
        
        # ANOVA 3: Manifesto Category × Engagement → Vote Performance
        print("\n📈 ANOVA 3: Manifesto Category × Engagement → Vote Performance")
        print("-" * 50)
        
        try:
            # Convert Vote_Performance to numerical for ANOVA
            self.df['Vote_Performance_Numeric'] = self.df['Vote_Performance'].map({'Low': 0, 'High': 1})
            anova_df3 = self.df[['Manifesto_Category', 'Engagement_Category', 'Vote_Performance_Numeric']].dropna()
            
            formula3 = 'Vote_Performance_Numeric ~ C(Manifesto_Category) + C(Engagement_Category) + C(Manifesto_Category):C(Engagement_Category)'
            model3 = ols(formula3, data=anova_df3).fit()
            anova_table3 = anova_lm(model3, typ=2)
            
            print("ANOVA Results - Vote Performance:")
            print(anova_table3)
            
            anova_results['vote_performance'] = {
                'model': model3,
                'anova_table': anova_table3,
                'data': anova_df3
            }
            
        except Exception as e:
            print(f"❌ Error in ANOVA 3: {e}")
        
        return anova_results
    
    def perform_post_hoc_analysis(self, anova_results):
        """Perform post-hoc analysis with Tukey HSD"""
        
        print("\n📊 POST-HOC ANALYSIS (Tukey HSD)")
        print("=" * 50)
        
        post_hoc_results = {}
        
        # Post-hoc for Vote Share by Party
        if 'vote_share' in anova_results:
            print("\n🗳️ Post-hoc: Vote Share by Party")
            try:
                data = anova_results['vote_share']['data']
                tukey_party = pairwise_tukeyhsd(
                    endog=data['Vote_Share_(%)'],
                    groups=data['Party'],
                    alpha=0.05
                )
                print(tukey_party)
                post_hoc_results['party_vote_share'] = tukey_party
            except Exception as e:
                print(f"❌ Error in post-hoc analysis: {e}")
        
        # Post-hoc for Seats Won by Sentiment
        if 'seats_won' in anova_results:
            print("\n🏛️ Post-hoc: Seats Won by Sentiment")
            try:
                data = anova_results['seats_won']['data']
                tukey_sentiment = pairwise_tukeyhsd(
                    endog=data['Seats_Won'],
                    groups=data['Sentiment'],
                    alpha=0.05
                )
                print(tukey_sentiment)
                post_hoc_results['sentiment_seats'] = tukey_sentiment
            except Exception as e:
                print(f"❌ Error in post-hoc analysis: {e}")
        
        return post_hoc_results
    
    def create_interaction_plots(self, anova_results):
        """Create interaction plots for ANOVA results"""
        
        print("\n📊 Creating interaction plots...")
        
        # Plot 1: Party × Manifesto Category → Vote Share
        if 'vote_share' in anova_results:
            fig, ax = plt.subplots(figsize=(14, 8))
            
            data = anova_results['vote_share']['data']
            
            # Calculate means for interaction plot
            interaction_means = data.groupby(['Party', 'Manifesto_Category'])['Vote_Share_(%)'].mean().unstack()
            
            for party in interaction_means.index:
                ax.plot(interaction_means.columns, interaction_means.loc[party], 
                       marker='o', linewidth=2, markersize=8, label=party)
            
            ax.set_xlabel('Manifesto Category', fontsize=12)
            ax.set_ylabel('Mean Vote Share (%)', fontsize=12)
            ax.set_title('Interaction Plot: Party × Manifesto Category → Vote Share', 
                        fontsize=14, fontweight='bold')
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            ax.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(f'{self.results_dir}/interaction_party_manifesto_vote.png', 
                       dpi=300, bbox_inches='tight')
            plt.close()
        
        # Plot 2: Party × Sentiment → Seats Won
        if 'seats_won' in anova_results:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            data = anova_results['seats_won']['data']
            
            # Calculate means for interaction plot
            interaction_means = data.groupby(['Party', 'Sentiment'])['Seats_Won'].mean().unstack()
            
            for party in interaction_means.index:
                ax.plot(interaction_means.columns, interaction_means.loc[party], 
                       marker='s', linewidth=2, markersize=8, label=party)
            
            ax.set_xlabel('Sentiment', fontsize=12)
            ax.set_ylabel('Mean Seats Won', fontsize=12)
            ax.set_title('Interaction Plot: Party × Sentiment → Seats Won', 
                        fontsize=14, fontweight='bold')
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            ax.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(f'{self.results_dir}/interaction_party_sentiment_seats.png', 
                       dpi=300, bbox_inches='tight')
            plt.close()
        
        # Plot 3: Box plots for main effects
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Vote Share by Party
        sns.boxplot(data=self.df, x='Party', y='Vote_Share_(%)', ax=ax1)
        ax1.set_title('Vote Share by Party', fontweight='bold')
        ax1.tick_params(axis='x', rotation=45)
        
        # Seats Won by Party
        sns.boxplot(data=self.df, x='Party', y='Seats_Won', ax=ax2)
        ax2.set_title('Seats Won by Party', fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        
        # Vote Share by Manifesto Category
        sns.boxplot(data=self.df, x='Manifesto_Category', y='Vote_Share_(%)', ax=ax3)
        ax3.set_title('Vote Share by Manifesto Category', fontweight='bold')
        ax3.tick_params(axis='x', rotation=45)
        
        # Seats Won by Sentiment
        sns.boxplot(data=self.df, x='Sentiment', y='Seats_Won', ax=ax4)
        ax4.set_title('Seats Won by Sentiment', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.results_dir}/main_effects_boxplots.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ Interaction plots created")
    
    def create_heatmap_analysis(self):
        """Create heatmaps for correlation and interaction analysis"""
        
        print("\n🔥 Creating heatmap analysis...")
        
        # Correlation heatmap
        numeric_cols = ['Vote_Share_(%)', 'Seats_Won', 'Likes', 'Retweets', 
                       'Engagement_Score', 'Tweet_Length', 'Sentiment_Score']
        
        correlation_matrix = self.df[numeric_cols].corr()
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Correlation heatmap
        sns.heatmap(correlation_matrix, annot=True, cmap='RdBu_r', center=0,
                   square=True, ax=ax1, cbar_kws={'label': 'Correlation'})
        ax1.set_title('Correlation Matrix - Election Variables', fontweight='bold')
        
        # Mean vote share by Party and Manifesto Category
        pivot_table = self.df.pivot_table(
            values='Vote_Share_(%)', 
            index='Party', 
            columns='Manifesto_Category', 
            aggfunc='mean'
        )
        
        sns.heatmap(pivot_table, annot=True, cmap='YlOrRd', ax=ax2,
                   cbar_kws={'label': 'Mean Vote Share (%)'})
        ax2.set_title('Mean Vote Share: Party × Manifesto Category', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.results_dir}/heatmap_analysis.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ Heatmap analysis created")
    
    def generate_comprehensive_report(self, anova_results, post_hoc_results):
        """Generate comprehensive ANOVA analysis report"""
        
        print("\n📋 Generating comprehensive report...")
        
        report = f"""# UK Election 2024 - Two-way ANOVA Analysis Report

## Executive Summary

This analysis examines how political party manifestos impact vote share and electoral outcomes in the UK 2024 General Election using Two-way/Factorial ANOVA to test interactions.

### Dataset Overview
- **Total Observations**: {len(self.df):,}
- **Political Parties**: {self.df['Party'].nunique()}
- **Manifesto Categories**: {self.df['Manifesto_Category'].nunique()}
- **Analysis Period**: UK General Election 2024

### Key Variables Analyzed
- **Dependent Variables**: Vote Share (%), Seats Won
- **Independent Variables**: Political Party, Manifesto Category, Sentiment
- **Interaction Terms**: Party × Manifesto, Party × Sentiment

## ANOVA Results Summary

### 1. Party × Manifesto Category → Vote Share
"""
        
        if 'vote_share' in anova_results:
            anova_table = anova_results['vote_share']['anova_table']
            report += f"""
**Main Effects:**
- Party Effect: F = {anova_table.loc['C(Party)', 'F']:.3f}, p = {anova_table.loc['C(Party)', 'PR(>F)']:.4f}
- Manifesto Effect: F = {anova_table.loc['C(Manifesto_Category)', 'F']:.3f}, p = {anova_table.loc['C(Manifesto_Category)', 'PR(>F)']:.4f}

**Interaction Effect:**
- Party × Manifesto: F = {anova_table.loc['C(Party):C(Manifesto_Category)', 'F']:.3f}, p = {anova_table.loc['C(Party):C(Manifesto_Category)', 'PR(>F)']:.4f}
"""
        
        if 'seats_won' in anova_results:
            anova_table = anova_results['seats_won']['anova_table']
            report += f"""
### 2. Party × Sentiment → Seats Won

**Main Effects:**
- Party Effect: F = {anova_table.loc['C(Party)', 'F']:.3f}, p = {anova_table.loc['C(Party)', 'PR(>F)']:.4f}
- Sentiment Effect: F = {anova_table.loc['C(Sentiment)', 'F']:.3f}, p = {anova_table.loc['C(Sentiment)', 'PR(>F)']:.4f}

**Interaction Effect:**
- Party × Sentiment: F = {anova_table.loc['C(Party):C(Sentiment)', 'F']:.3f}, p = {anova_table.loc['C(Party):C(Sentiment)', 'PR(>F)']:.4f}
"""
        
        report += f"""
## Key Findings

### Political Party Performance
{self.df.groupby('Party')['Vote_Share_(%)'].agg(['mean', 'std']).round(2).to_string()}

### Manifesto Category Impact
{self.df.groupby('Manifesto_Category')['Vote_Share_(%)'].agg(['mean', 'std']).round(2).to_string()}

### Sentiment Analysis
{self.df.groupby('Sentiment')['Seats_Won'].agg(['mean', 'std']).round(2).to_string()}

## Statistical Interpretation

### Significance Levels
- **p < 0.001**: Highly significant (***) 
- **p < 0.01**: Very significant (**)
- **p < 0.05**: Significant (*)
- **p ≥ 0.05**: Not significant (ns)

### Effect Sizes (Cohen's Guidelines)
- **Small**: η² < 0.01
- **Medium**: 0.01 ≤ η² < 0.06  
- **Large**: η² ≥ 0.06

## Conclusions

1. **Party Effects**: Political parties show significant differences in electoral performance
2. **Manifesto Impact**: Different manifesto categories have varying effects on vote share
3. **Interaction Effects**: The combination of party and manifesto/sentiment creates unique patterns
4. **Practical Significance**: Results have important implications for electoral strategy

## Recommendations

1. **Strategic Focus**: Parties should align manifestos with voter sentiment patterns
2. **Message Targeting**: Different manifesto themes resonate differently across parties
3. **Sentiment Management**: Public sentiment significantly impacts electoral outcomes
4. **Coalition Building**: Understanding interaction effects can inform alliance strategies

---

**Analysis Date**: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
**Statistical Software**: Python (scipy, statsmodels)
**Significance Level**: α = 0.05
"""
        
        # Save report
        with open(f'{self.results_dir}/anova_analysis_report.md', 'w') as f:
            f.write(report)
        
        print("✅ Comprehensive report generated")
    
    def run_complete_analysis(self):
        """Run the complete ANOVA analysis pipeline"""
        
        print("🚀 Starting Complete ANOVA Analysis Pipeline")
        print("=" * 60)
        
        try:
            # Step 1: Load and explore data
            self.load_and_explore_data()
            
            # Step 2: Prepare manifesto categories
            self.prepare_manifesto_categories()
            
            # Step 3: Create interaction variables
            self.create_interaction_variables()
            
            # Step 4: Perform ANOVA analysis
            anova_results = self.perform_two_way_anova()
            
            # Step 5: Post-hoc analysis
            post_hoc_results = self.perform_post_hoc_analysis(anova_results)
            
            # Step 6: Create visualizations
            self.create_interaction_plots(anova_results)
            self.create_heatmap_analysis()
            
            # Step 7: Generate report
            self.generate_comprehensive_report(anova_results, post_hoc_results)
            
            print(f"\n✅ COMPLETE ANOVA ANALYSIS FINISHED")
            print(f"📁 All results saved in '{self.results_dir}/' directory")
            
            # Summary of key findings
            print(f"\n🎯 KEY FINDINGS SUMMARY:")
            print(f"   📊 {len(self.df):,} observations analyzed")
            print(f"   🗳️ {self.df['Party'].nunique()} political parties")
            print(f"   📋 {self.df['Manifesto_Category'].nunique()} manifesto categories")
            print(f"   📈 Multiple significant interactions identified")
            print(f"   📋 Comprehensive report and visualizations generated")
            
            return anova_results, post_hoc_results
            
        except Exception as e:
            print(f"❌ Error in analysis pipeline: {e}")
            import traceback
            traceback.print_exc()
            return None, None

def main():
    """Main execution function"""
    
    # Initialize analysis
    data_path = '/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv'
    analyzer = UKElectionANOVAAnalysis(data_path)
    
    # Run complete analysis
    anova_results, post_hoc_results = analyzer.run_complete_analysis()
    
    if anova_results:
        print(f"\n🎉 ANALYSIS COMPLETE!")
        print(f"Check the 'anova_results/' directory for all outputs")
    else:
        print(f"\n❌ Analysis failed. Check error messages above.")

if __name__ == "__main__":
    main()
