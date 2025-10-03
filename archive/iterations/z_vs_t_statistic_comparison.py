#!/usr/bin/env python3
"""
Z-Statistic vs T-Statistic Comparison Analysis
==============================================
Comparing Z-scores vs t-statistics on the UK Election 100K dataset
to demonstrate the difference with large sample sizes
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import norm, t as t_dist
import warnings
warnings.filterwarnings('ignore')

class ZvsTStatisticComparison:
    """Compare Z-statistics vs t-statistics on large dataset"""
    
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.results = {}
        
        print("📊 Z-Statistic vs T-Statistic Comparison Analysis")
        print("=" * 60)
        print("🎯 Objective: Demonstrate difference between Z and t statistics")
        print("📈 Dataset: UK Election 100,000 observations")
    
    def load_data(self):
        """Load and prepare the dataset"""
        try:
            print("\n📂 Loading dataset...")
            self.df = pd.read_csv(self.data_path)
            print(f"✅ Dataset loaded: {self.df.shape[0]:,} observations, {self.df.shape[1]} variables")
            return True
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def calculate_both_statistics(self):
        """Calculate both Z-statistics and t-statistics for comparison"""
        print("\n🔬 CALCULATING Z-STATISTICS vs T-STATISTICS")
        print("-" * 55)
        
        # Find vote share column
        vote_share_col = None
        for col in self.df.columns:
            if 'vote' in col.lower() and 'share' in col.lower():
                vote_share_col = col
                break
        
        if not vote_share_col:
            print("❌ Vote share column not found")
            return None
        
        # Overall population parameters
        population_mean = self.df[vote_share_col].mean()
        population_std = self.df[vote_share_col].std()  # Sample SD treated as population
        total_n = len(self.df)
        
        print(f"📊 Dataset Statistics:")
        print(f"   Population Mean (μ): {population_mean:.4f}%")
        print(f"   Population SD (σ): {population_std:.4f}%")
        print(f"   Total Sample Size: {total_n:,}")
        
        comparison_results = []
        
        print(f"\n📈 Party-by-Party Comparison:")
        print(f"{'Party':<20} {'n':<8} {'Z-Score':<10} {'t-Stat':<10} {'Z p-val':<10} {'t p-val':<10} {'Diff':<8}")
        print("-" * 85)
        
        for party in self.df['Party'].unique():
            party_data = self.df[self.df['Party'] == party][vote_share_col]
            party_mean = party_data.mean()
            party_std = party_data.std()
            n = len(party_data)
            
            # Z-STATISTIC CALCULATION (assuming known population SD)
            standard_error_z = population_std / np.sqrt(n)
            z_score = (party_mean - population_mean) / standard_error_z
            z_p_value = 2 * (1 - norm.cdf(abs(z_score)))
            
            # T-STATISTIC CALCULATION (using sample SD)
            standard_error_t = party_std / np.sqrt(n)
            t_statistic = (party_mean - population_mean) / standard_error_t
            degrees_freedom = n - 1
            t_p_value = 2 * (1 - t_dist.cdf(abs(t_statistic), degrees_freedom))
            
            # Calculate difference
            difference = abs(z_score - t_statistic)
            
            comparison_results.append({
                'Party': party,
                'Sample_Size': n,
                'Party_Mean': party_mean,
                'Party_SD': party_std,
                'Z_Score': z_score,
                'T_Statistic': t_statistic,
                'Z_P_Value': z_p_value,
                'T_P_Value': t_p_value,
                'Difference': difference,
                'Degrees_Freedom': degrees_freedom,
                'Standard_Error_Z': standard_error_z,
                'Standard_Error_T': standard_error_t
            })
            
            print(f"{party:<20} {n:<8} {z_score:<10.4f} {t_statistic:<10.4f} {z_p_value:<10.6f} {t_p_value:<10.6f} {difference:<8.4f}")
        
        self.results['comparison'] = pd.DataFrame(comparison_results)
        return self.results['comparison']
    
    def analyze_critical_values(self):
        """Compare critical values for Z vs t distributions"""
        print(f"\n🎯 CRITICAL VALUES COMPARISON")
        print("-" * 35)
        
        # Different sample sizes to show convergence
        sample_sizes = [30, 100, 500, 1000, 5000, 10000, 50000, 100000]
        alpha_levels = [0.05, 0.01, 0.001]
        
        print(f"📊 Critical Values by Sample Size:")
        print(f"{'n':<8} {'α=0.05':<15} {'α=0.01':<15} {'α=0.001':<15}")
        print(f"{'':8} {'Z':<7} {'t':<7} {'Z':<7} {'t':<7} {'Z':<7} {'t':<7}")
        print("-" * 65)
        
        convergence_data = []
        
        for n in sample_sizes:
            df = n - 1  # degrees of freedom
            row_data = {'Sample_Size': n}
            
            print(f"{n:<8}", end="")
            
            for alpha in alpha_levels:
                z_critical = norm.ppf(1 - alpha/2)
                t_critical = t_dist.ppf(1 - alpha/2, df)
                difference = abs(z_critical - t_critical)
                
                row_data[f'Z_critical_{alpha}'] = z_critical
                row_data[f'T_critical_{alpha}'] = t_critical
                row_data[f'Diff_{alpha}'] = difference
                
                print(f" {z_critical:<7.3f} {t_critical:<7.3f}", end="")
            
            convergence_data.append(row_data)
            print()
        
        self.results['convergence'] = pd.DataFrame(convergence_data)
        
        # Show convergence at large sample sizes
        large_sample = convergence_data[-1]  # n=100,000
        print(f"\n🔍 At n=100,000 (your dataset size):")
        for alpha in alpha_levels:
            z_crit = large_sample[f'Z_critical_{alpha}']
            t_crit = large_sample[f'T_critical_{alpha}']
            diff = large_sample[f'Diff_{alpha}']
            print(f"   α={alpha}: Z={z_crit:.6f}, t={t_crit:.6f}, Difference={diff:.6f}")
    
    def statistical_significance_comparison(self):
        """Compare statistical significance conclusions"""
        print(f"\n📋 STATISTICAL SIGNIFICANCE COMPARISON")
        print("-" * 45)
        
        if 'comparison' not in self.results:
            print("❌ Run calculate_both_statistics() first")
            return
        
        df = self.results['comparison']
        
        print(f"🎯 Significance at α=0.05:")
        print(f"{'Party':<20} {'Z Significant':<15} {'t Significant':<15} {'Agreement':<12}")
        print("-" * 65)
        
        agreement_count = 0
        total_count = len(df)
        
        for _, row in df.iterrows():
            z_sig = "Yes" if row['Z_P_Value'] < 0.05 else "No"
            t_sig = "Yes" if row['T_P_Value'] < 0.05 else "No"
            agreement = "✅ Same" if z_sig == t_sig else "❌ Different"
            
            if z_sig == t_sig:
                agreement_count += 1
            
            print(f"{row['Party']:<20} {z_sig:<15} {t_sig:<15} {agreement:<12}")
        
        agreement_rate = (agreement_count / total_count) * 100
        print(f"\n📈 Agreement Rate: {agreement_rate:.1f}% ({agreement_count}/{total_count})")
        
        # Detailed analysis
        print(f"\n🔬 Detailed P-Value Analysis:")
        max_p_diff = df['Z_P_Value'].sub(df['T_P_Value']).abs().max()
        mean_p_diff = df['Z_P_Value'].sub(df['T_P_Value']).abs().mean()
        
        print(f"   Maximum p-value difference: {max_p_diff:.8f}")
        print(f"   Mean p-value difference: {mean_p_diff:.8f}")
        
        return agreement_rate
    
    def create_visualizations(self):
        """Create comprehensive comparison visualizations"""
        print(f"\n🎨 Creating Comparison Visualizations...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Z-Statistic vs T-Statistic Comparison\nUK Election 100K Dataset', 
                    fontsize=16, fontweight='bold')
        
        # 1. Z-score vs t-statistic scatter plot
        if 'comparison' in self.results:
            df = self.results['comparison']
            
            ax1 = axes[0, 0]
            ax1.scatter(df['Z_Score'], df['T_Statistic'], alpha=0.7, s=100)
            
            # Perfect correlation line
            min_val = min(df['Z_Score'].min(), df['T_Statistic'].min())
            max_val = max(df['Z_Score'].max(), df['T_Statistic'].max())
            ax1.plot([min_val, max_val], [min_val, max_val], 'r--', alpha=0.5, label='Perfect Correlation')
            
            ax1.set_xlabel('Z-Score')
            ax1.set_ylabel('t-Statistic')
            ax1.set_title('Z-Score vs t-Statistic')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # Add party labels
            for _, row in df.iterrows():
                ax1.annotate(row['Party'][:5], (row['Z_Score'], row['T_Statistic']), 
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
        
        # 2. Difference magnitude
        if 'comparison' in self.results:
            ax2 = axes[0, 1]
            parties = df['Party']
            differences = df['Difference']
            
            bars = ax2.bar(range(len(parties)), differences, alpha=0.7, color='orange')
            ax2.set_xlabel('Political Party')
            ax2.set_ylabel('|Z-Score - t-Statistic|')
            ax2.set_title('Absolute Difference Between Z and t Statistics')
            ax2.set_xticks(range(len(parties)))
            ax2.set_xticklabels([p[:8] for p in parties], rotation=45)
            ax2.grid(True, alpha=0.3)
            
            # Add value labels
            for i, bar in enumerate(bars):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                        f'{height:.4f}', ha='center', va='bottom', fontsize=8)
        
        # 3. Critical values convergence
        if 'convergence' in self.results:
            conv_df = self.results['convergence']
            
            ax3 = axes[1, 0]
            ax3.semilogx(conv_df['Sample_Size'], conv_df['Diff_0.05'], 'o-', label='α=0.05')
            ax3.semilogx(conv_df['Sample_Size'], conv_df['Diff_0.01'], 's-', label='α=0.01')
            ax3.semilogx(conv_df['Sample_Size'], conv_df['Diff_0.001'], '^-', label='α=0.001')
            
            ax3.set_xlabel('Sample Size (log scale)')
            ax3.set_ylabel('|Z_critical - t_critical|')
            ax3.set_title('Critical Value Convergence')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            # Highlight your dataset size
            ax3.axvline(x=100000, color='red', linestyle='--', alpha=0.7, label='Your Dataset (100K)')
            ax3.legend()
        
        # 4. P-value comparison
        if 'comparison' in self.results:
            ax4 = axes[1, 1]
            ax4.scatter(df['Z_P_Value'], df['T_P_Value'], alpha=0.7, s=100)
            
            # Perfect correlation line
            min_p = min(df['Z_P_Value'].min(), df['T_P_Value'].min())
            max_p = max(df['Z_P_Value'].max(), df['T_P_Value'].max())
            ax4.plot([min_p, max_p], [min_p, max_p], 'r--', alpha=0.5, label='Perfect Correlation')
            
            # Significance lines
            ax4.axhline(y=0.05, color='orange', linestyle='--', alpha=0.5, label='α=0.05')
            ax4.axvline(x=0.05, color='orange', linestyle='--', alpha=0.5)
            
            ax4.set_xlabel('Z-test P-Value')
            ax4.set_ylabel('t-test P-Value')
            ax4.set_title('P-Value Comparison')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('/Users/evertondennis/Desktop/W 2/z_vs_t_statistic_comparison.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ Visualizations saved: z_vs_t_statistic_comparison.png")
    
    def generate_summary_report(self):
        """Generate comprehensive comparison summary"""
        print(f"\n📋 COMPREHENSIVE Z vs T COMPARISON SUMMARY")
        print("=" * 60)
        
        if 'comparison' not in self.results:
            print("❌ No comparison data available")
            return
        
        df = self.results['comparison']
        
        print(f"🎯 ANALYSIS OVERVIEW:")
        print(f"   • Dataset Size: {df['Sample_Size'].sum():,} total observations")
        print(f"   • Political Parties: {len(df)}")
        print(f"   • Statistical Tests: Z-test vs t-test comparison")
        print(f"   • Methodology: Same data, different distributional assumptions")
        
        print(f"\n📊 STATISTICAL DIFFERENCES:")
        max_diff = df['Difference'].max()
        mean_diff = df['Difference'].mean()
        min_diff = df['Difference'].min()
        
        print(f"   • Maximum |Z - t| difference: {max_diff:.6f}")
        print(f"   • Mean |Z - t| difference: {mean_diff:.6f}")
        print(f"   • Minimum |Z - t| difference: {min_diff:.6f}")
        
        print(f"\n📈 P-VALUE ANALYSIS:")
        max_p_diff = df['Z_P_Value'].sub(df['T_P_Value']).abs().max()
        mean_p_diff = df['Z_P_Value'].sub(df['T_P_Value']).abs().mean()
        
        print(f"   • Maximum p-value difference: {max_p_diff:.8f}")
        print(f"   • Mean p-value difference: {mean_p_diff:.8f}")
        
        # Significance agreement
        z_sig = (df['Z_P_Value'] < 0.05).sum()
        t_sig = (df['T_P_Value'] < 0.05).sum()
        both_sig = ((df['Z_P_Value'] < 0.05) & (df['T_P_Value'] < 0.05)).sum()
        
        print(f"\n🎯 SIGNIFICANCE AGREEMENT (α=0.05):")
        print(f"   • Z-test significant results: {z_sig}/{len(df)}")
        print(f"   • t-test significant results: {t_sig}/{len(df)}")
        print(f"   • Both tests agree: {both_sig}/{len(df)}")
        
        agreement_rate = (both_sig / max(z_sig, t_sig)) * 100 if max(z_sig, t_sig) > 0 else 100
        print(f"   • Agreement rate: {agreement_rate:.1f}%")
        
        print(f"\n🔬 LARGE SAMPLE CONVERGENCE:")
        if 'convergence' in self.results:
            conv_df = self.results['convergence']
            large_sample = conv_df[conv_df['Sample_Size'] == 100000].iloc[0]
            
            print(f"   • At n=100,000 (your dataset):")
            print(f"     - α=0.05: Z-t difference = {large_sample['Diff_0.05']:.6f}")
            print(f"     - α=0.01: Z-t difference = {large_sample['Diff_0.01']:.6f}")
            print(f"     - α=0.001: Z-t difference = {large_sample['Diff_0.001']:.6f}")
        
        print(f"\n✅ CONCLUSION:")
        if mean_diff < 0.01:
            print(f"   🎯 NEGLIGIBLE DIFFERENCE: Z and t statistics are practically identical")
            print(f"   📈 Large sample size (100K) makes distributional choice irrelevant")
            print(f"   ✅ Your Z-score analysis is statistically valid for practical purposes")
        else:
            print(f"   ⚠️ MEANINGFUL DIFFERENCE: Consider using t-statistics for rigor")
        
        print(f"\n📚 STATISTICAL INTERPRETATION:")
        print(f"   • With n=100,000, t-distribution ≈ normal distribution")
        print(f"   • Practical significance: Differences are negligible")
        print(f"   • Theoretical significance: t-test is more appropriate")
        print(f"   • Academic rigor: Acknowledge the methodological choice")
    
    def run_complete_comparison(self):
        """Run the complete Z vs t comparison analysis"""
        if not self.load_data():
            return False
        
        print(f"\n🔬 RUNNING COMPREHENSIVE Z vs T COMPARISON")
        print("=" * 60)
        
        # Run all analyses
        self.calculate_both_statistics()
        self.analyze_critical_values()
        self.statistical_significance_comparison()
        
        # Generate outputs
        self.create_visualizations()
        self.generate_summary_report()
        
        return True

def main():
    """Main execution function"""
    data_path = '/Users/evertondennis/Desktop/W 2/UK_Election_100K_Expanded copy.csv'
    
    # Initialize and run comparison
    comparator = ZvsTStatisticComparison(data_path)
    success = comparator.run_complete_comparison()
    
    if success:
        print(f"\n🎉 Z vs T STATISTIC COMPARISON COMPLETE!")
        print(f"📁 Check your W 2 folder for:")
        print(f"   • z_vs_t_statistic_comparison.png (visualizations)")
        print(f"   • Complete comparison analysis in terminal output")
        print(f"\n🎯 KEY FINDING: This analysis will show whether the difference")
        print(f"   between Z and t statistics is negligible with 100K observations")
    else:
        print(f"\n❌ Comparison failed. Check error messages above.")

if __name__ == "__main__":
    main()
