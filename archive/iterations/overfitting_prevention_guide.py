#!/usr/bin/env python3
"""
Overfitting Prevention: Comprehensive Guide and Implementation
Practical techniques to prevent overfitting in machine learning models
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import (cross_val_score, LeaveOneOut, KFold, 
                                   validation_curve, learning_curve)
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

def demonstrate_overfitting_problem():
    """Demonstrate the overfitting problem with our small dataset"""
    print("="*80)
    print("OVERFITTING PREVENTION: COMPREHENSIVE GUIDE")
    print("="*80)
    
    # Load our small dataset (6 leaders)
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    
    print(f"\n🚨 THE OVERFITTING PROBLEM:")
    print(f"   • Sample size: {len(leader_stats)} leaders")
    print(f"   • Features: 4 (Sentiment, Confidence, Engagement, Tweet_Count)")
    print(f"   • Feature-to-sample ratio: {4/len(leader_stats):.2f}")
    print(f"   • Rule of thumb: Need 10-20 samples per feature")
    print(f"   • Required samples: 40-80 (we have only 6)")
    
    # Demonstrate overfitting with polynomial features
    X = leader_stats[['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']]
    y = leader_stats['Avg_Vote_Share']
    
    from sklearn.preprocessing import PolynomialFeatures
    from sklearn.linear_model import LinearRegression
    
    # Show how complexity affects overfitting
    degrees = [1, 2, 3, 4, 5]
    train_scores = []
    
    for degree in degrees:
        poly = PolynomialFeatures(degree=degree)
        X_poly = poly.fit_transform(X)
        
        model = LinearRegression()
        model.fit(X_poly, y)
        train_score = model.score(X_poly, y)
        train_scores.append(train_score)
        
        print(f"   • Degree {degree}: {X_poly.shape[1]} features, R² = {train_score:.3f}")
    
    print(f"\n   ⚠️ Notice: R² increases with complexity (classic overfitting)")
    
    return X, y

def technique_1_regularization(X, y):
    """Technique 1: Regularization (Ridge, Lasso, ElasticNet)"""
    print(f"\n" + "="*60)
    print("TECHNIQUE 1: REGULARIZATION")
    print("="*60)
    
    print(f"\n📖 THEORY:")
    print(f"   • Adds penalty term to loss function")
    print(f"   • Ridge (L2): Shrinks coefficients toward zero")
    print(f"   • Lasso (L1): Can set coefficients to exactly zero")
    print(f"   • ElasticNet: Combines L1 and L2 penalties")
    
    # Standardize features (important for regularization)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Test different regularization strengths
    alphas = [0.01, 0.1, 1.0, 10.0, 100.0]
    
    print(f"\n🔧 IMPLEMENTATION:")
    
    for alpha in alphas:
        # Ridge Regression
        ridge = Ridge(alpha=alpha)
        ridge_scores = cross_val_score(ridge, X_scaled, y, cv=3, scoring='r2')
        
        # Lasso Regression
        lasso = Lasso(alpha=alpha)
        lasso_scores = cross_val_score(lasso, X_scaled, y, cv=3, scoring='r2')
        
        print(f"   α={alpha:6.2f}: Ridge CV R² = {ridge_scores.mean():6.3f} ± {ridge_scores.std():.3f}")
        print(f"   α={alpha:6.2f}: Lasso CV R² = {lasso_scores.mean():6.3f} ± {lasso_scores.std():.3f}")
    
    # Find optimal alpha using validation curve
    ridge = Ridge()
    train_scores, val_scores = validation_curve(
        ridge, X_scaled, y, param_name='alpha', param_range=alphas,
        cv=3, scoring='r2'
    )
    
    optimal_alpha = alphas[np.argmax(val_scores.mean(axis=1))]
    print(f"\n   ✅ Optimal Ridge α: {optimal_alpha}")
    
    return optimal_alpha

def technique_2_feature_selection(X, y):
    """Technique 2: Feature Selection and Dimensionality Reduction"""
    print(f"\n" + "="*60)
    print("TECHNIQUE 2: FEATURE SELECTION")
    print("="*60)
    
    print(f"\n📖 THEORY:")
    print(f"   • Reduce number of features to prevent overfitting")
    print(f"   • Methods: Univariate selection, RFE, PCA")
    print(f"   • Goal: Keep most informative features only")
    
    from sklearn.feature_selection import SelectKBest, f_regression, RFE
    from sklearn.decomposition import PCA
    
    # Univariate feature selection
    print(f"\n🔧 UNIVARIATE FEATURE SELECTION:")
    
    selector = SelectKBest(score_func=f_regression, k=2)  # Select top 2 features
    X_selected = selector.fit_transform(X, y)
    
    # Get selected feature names
    feature_names = ['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']
    selected_features = [feature_names[i] for i in selector.get_support(indices=True)]
    scores = selector.scores_
    
    print(f"   • Selected features: {selected_features}")
    for i, (feature, score) in enumerate(zip(feature_names, scores)):
        status = "✓" if i in selector.get_support(indices=True) else "✗"
        print(f"     {status} {feature}: F-score = {score:.3f}")
    
    # Recursive Feature Elimination
    print(f"\n🔧 RECURSIVE FEATURE ELIMINATION:")
    
    estimator = Ridge(alpha=1.0)
    rfe = RFE(estimator, n_features_to_select=2)
    X_rfe = rfe.fit_transform(X, y)
    
    rfe_features = [feature_names[i] for i in range(len(feature_names)) if rfe.support_[i]]
    print(f"   • RFE selected features: {rfe_features}")
    
    # Principal Component Analysis
    print(f"\n🔧 PRINCIPAL COMPONENT ANALYSIS:")
    
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(StandardScaler().fit_transform(X))
    
    print(f"   • Explained variance ratio: {pca.explained_variance_ratio_}")
    print(f"   • Total variance explained: {pca.explained_variance_ratio_.sum():.3f}")
    
    return X_selected, selected_features

def technique_3_cross_validation_strategies(X, y):
    """Technique 3: Advanced Cross-Validation for Small Samples"""
    print(f"\n" + "="*60)
    print("TECHNIQUE 3: CROSS-VALIDATION STRATEGIES")
    print("="*60)
    
    print(f"\n📖 THEORY:")
    print(f"   • K-Fold CV: Split data into k folds")
    print(f"   • Leave-One-Out CV: Ultimate small sample CV")
    print(f"   • Stratified CV: Maintain target distribution")
    
    from sklearn.model_selection import LeaveOneOut, StratifiedKFold
    
    model = Ridge(alpha=1.0)
    
    print(f"\n🔧 CROSS-VALIDATION COMPARISON:")
    
    # Standard K-Fold (k=3 for small sample)
    kfold_scores = cross_val_score(model, X, y, cv=3, scoring='r2')
    print(f"   • 3-Fold CV: R² = {kfold_scores.mean():.3f} ± {kfold_scores.std():.3f}")
    
    # Leave-One-Out CV (best for very small samples)
    loo_scores = cross_val_score(model, X, y, cv=LeaveOneOut(), scoring='r2')
    print(f"   • Leave-One-Out CV: R² = {loo_scores.mean():.3f} ± {loo_scores.std():.3f}")
    
    # Bootstrap validation
    print(f"\n🔧 BOOTSTRAP VALIDATION:")
    
    n_bootstrap = 1000
    bootstrap_scores = []
    
    for _ in range(n_bootstrap):
        # Bootstrap sample
        indices = np.random.choice(len(X), size=len(X), replace=True)
        X_boot = X.iloc[indices]
        y_boot = y.iloc[indices]
        
        # Out-of-bag validation
        oob_indices = list(set(range(len(X))) - set(indices))
        if len(oob_indices) > 0:
            X_oob = X.iloc[oob_indices]
            y_oob = y.iloc[oob_indices]
            
            model.fit(X_boot, y_boot)
            score = model.score(X_oob, y_oob)
            bootstrap_scores.append(score)
    
    if bootstrap_scores:
        print(f"   • Bootstrap validation: R² = {np.mean(bootstrap_scores):.3f} ± {np.std(bootstrap_scores):.3f}")
        print(f"   • 95% CI: [{np.percentile(bootstrap_scores, 2.5):.3f}, {np.percentile(bootstrap_scores, 97.5):.3f}]")

def technique_4_ensemble_methods(X, y):
    """Technique 4: Ensemble Methods with Regularization"""
    print(f"\n" + "="*60)
    print("TECHNIQUE 4: ENSEMBLE METHODS")
    print("="*60)
    
    print(f"\n📖 THEORY:")
    print(f"   • Combine multiple models to reduce overfitting")
    print(f"   • Random Forest: Bootstrap + feature sampling")
    print(f"   • Gradient Boosting: Sequential error correction")
    print(f"   • Voting/Averaging: Combine different algorithms")
    
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.ensemble import VotingRegressor
    
    print(f"\n🔧 REGULARIZED ENSEMBLE METHODS:")
    
    # Random Forest with constraints
    rf_params = {
        'n_estimators': 50,          # Fewer trees
        'max_depth': 2,              # Shallow trees
        'min_samples_split': 3,      # Require more samples to split
        'min_samples_leaf': 2,       # Require more samples in leaves
        'max_features': 2,           # Limit feature sampling
        'random_state': 42
    }
    
    rf = RandomForestRegressor(**rf_params)
    rf_scores = cross_val_score(rf, X, y, cv=3, scoring='r2')
    print(f"   • Regularized Random Forest: R² = {rf_scores.mean():.3f} ± {rf_scores.std():.3f}")
    
    # Gradient Boosting with regularization
    gb_params = {
        'n_estimators': 20,          # Fewer boosting stages
        'max_depth': 2,              # Shallow trees
        'learning_rate': 0.1,        # Slower learning
        'subsample': 0.8,            # Stochastic gradient boosting
        'random_state': 42
    }
    
    gb = GradientBoostingRegressor(**gb_params)
    gb_scores = cross_val_score(gb, X, y, cv=3, scoring='r2')
    print(f"   • Regularized Gradient Boosting: R² = {gb_scores.mean():.3f} ± {gb_scores.std():.3f}")
    
    # Voting ensemble
    voting_ensemble = VotingRegressor([
        ('ridge', Ridge(alpha=1.0)),
        ('rf', RandomForestRegressor(**rf_params)),
        ('gb', GradientBoostingRegressor(**gb_params))
    ])
    
    voting_scores = cross_val_score(voting_ensemble, X, y, cv=3, scoring='r2')
    print(f"   • Voting Ensemble: R² = {voting_scores.mean():.3f} ± {voting_scores.std():.3f}")

def technique_5_data_strategies():
    """Technique 5: Data Collection and Augmentation Strategies"""
    print(f"\n" + "="*60)
    print("TECHNIQUE 5: DATA STRATEGIES")
    print("="*60)
    
    print(f"\n📖 DATA COLLECTION STRATEGIES:")
    print(f"   • Collect more samples (most effective solution)")
    print(f"   • Expand to more political parties/leaders")
    print(f"   • Include historical election data")
    print(f"   • Add regional/local politicians")
    print(f"   • Cross-country comparative analysis")
    
    print(f"\n📖 DATA AUGMENTATION TECHNIQUES:")
    print(f"   • Synthetic data generation (GANs, VAEs)")
    print(f"   • Bootstrap sampling with noise")
    print(f"   • Time-series augmentation (if temporal data)")
    print(f"   • Feature engineering from existing data")
    
    print(f"\n🎯 PRACTICAL RECOMMENDATIONS:")
    print(f"   1. TARGET SAMPLE SIZE:")
    print(f"      • Minimum: 30 samples (statistical rule)")
    print(f"      • Recommended: 100+ samples for ML")
    print(f"      • Ideal: 1000+ samples for complex models")
    
    print(f"\n   2. FEATURE ENGINEERING:")
    print(f"      • Create interaction terms carefully")
    print(f"      • Use domain knowledge for feature creation")
    print(f"      • Apply dimensionality reduction techniques")
    
    print(f"\n   3. MODEL SELECTION:")
    print(f"      • Start with simple models (linear regression)")
    print(f"      • Add complexity gradually")
    print(f"      • Use regularization from the beginning")
    
    # Demonstrate synthetic data generation
    print(f"\n🔧 SYNTHETIC DATA EXAMPLE:")
    
    # Load original data
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    
    # Simple synthetic data generation using noise
    np.random.seed(42)
    n_synthetic = 20
    
    synthetic_data = []
    for _ in range(n_synthetic):
        # Pick a random original sample
        base_idx = np.random.randint(0, len(leader_stats))
        base_sample = leader_stats.iloc[base_idx].copy()
        
        # Add small random noise
        noise_level = 0.1
        for col in ['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement']:
            if col in base_sample:
                original_value = base_sample[col]
                noise = np.random.normal(0, abs(original_value) * noise_level)
                base_sample[col] = original_value + noise
        
        synthetic_data.append(base_sample)
    
    synthetic_df = pd.DataFrame(synthetic_data)
    print(f"   • Generated {len(synthetic_df)} synthetic samples")
    print(f"   • Original + Synthetic: {len(leader_stats) + len(synthetic_df)} total samples")

def create_overfitting_visualizations():
    """Create visualizations showing overfitting prevention techniques"""
    print(f"\n🎨 CREATING OVERFITTING PREVENTION VISUALIZATIONS...")
    
    # Load data
    leader_stats = pd.read_csv('/Users/evertondennis/Desktop/W 2/leader_sentiment_analysis_results.csv')
    X = leader_stats[['Avg_Sentiment', 'Avg_Confidence', 'Avg_Engagement', 'Tweet_Count']]
    y = leader_stats['Avg_Vote_Share']
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Overfitting Prevention Techniques', fontsize=16, fontweight='bold')
    
    # 1. Regularization Path
    ax1 = axes[0, 0]
    alphas = np.logspace(-3, 2, 50)
    
    ridge = Ridge()
    train_scores, val_scores = validation_curve(
        ridge, StandardScaler().fit_transform(X), y,
        param_name='alpha', param_range=alphas, cv=3, scoring='r2'
    )
    
    ax1.semilogx(alphas, train_scores.mean(axis=1), 'b-', label='Training Score')
    ax1.semilogx(alphas, val_scores.mean(axis=1), 'r-', label='Validation Score')
    ax1.fill_between(alphas, train_scores.mean(axis=1) - train_scores.std(axis=1),
                     train_scores.mean(axis=1) + train_scores.std(axis=1), alpha=0.1, color='blue')
    ax1.fill_between(alphas, val_scores.mean(axis=1) - val_scores.std(axis=1),
                     val_scores.mean(axis=1) + val_scores.std(axis=1), alpha=0.1, color='red')
    ax1.set_xlabel('Regularization Parameter (α)')
    ax1.set_ylabel('R² Score')
    ax1.set_title('Ridge Regularization Path', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Learning Curves
    ax2 = axes[0, 1]
    train_sizes = np.linspace(0.1, 1.0, 5)
    
    train_sizes_abs, train_scores_lc, val_scores_lc = learning_curve(
        Ridge(alpha=1.0), X, y, train_sizes=train_sizes, cv=3, scoring='r2'
    )
    
    ax2.plot(train_sizes_abs, train_scores_lc.mean(axis=1), 'b-', label='Training Score')
    ax2.plot(train_sizes_abs, val_scores_lc.mean(axis=1), 'r-', label='Validation Score')
    ax2.fill_between(train_sizes_abs, train_scores_lc.mean(axis=1) - train_scores_lc.std(axis=1),
                     train_scores_lc.mean(axis=1) + train_scores_lc.std(axis=1), alpha=0.1, color='blue')
    ax2.fill_between(train_sizes_abs, val_scores_lc.mean(axis=1) - val_scores_lc.std(axis=1),
                     val_scores_lc.mean(axis=1) + val_scores_lc.std(axis=1), alpha=0.1, color='red')
    ax2.set_xlabel('Training Set Size')
    ax2.set_ylabel('R² Score')
    ax2.set_title('Learning Curves', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. Feature Importance (Random Forest)
    ax3 = axes[1, 0]
    rf = RandomForestRegressor(n_estimators=50, max_depth=2, random_state=42)
    rf.fit(X, y)
    
    feature_names = ['Sentiment', 'Confidence', 'Engagement', 'Tweet_Count']
    importances = rf.feature_importances_
    
    bars = ax3.bar(feature_names, importances)
    ax3.set_title('Feature Importance (Regularized RF)', fontweight='bold')
    ax3.set_ylabel('Importance')
    ax3.tick_params(axis='x', rotation=45)
    
    # Color bars by importance
    for i, bar in enumerate(bars):
        bar.set_color(plt.cm.viridis(importances[i] / max(importances)))
    
    # 4. Cross-Validation Scores Comparison
    ax4 = axes[1, 1]
    
    models = ['Linear', 'Ridge', 'Lasso', 'RF (Reg)', 'Ensemble']
    cv_scores = []
    
    # Calculate CV scores for different models
    from sklearn.linear_model import LinearRegression
    
    models_list = [
        LinearRegression(),
        Ridge(alpha=1.0),
        Lasso(alpha=0.1),
        RandomForestRegressor(n_estimators=50, max_depth=2, random_state=42),
        VotingRegressor([
            ('ridge', Ridge(alpha=1.0)),
            ('rf', RandomForestRegressor(n_estimators=50, max_depth=2, random_state=42))
        ])
    ]
    
    for model in models_list:
        scores = cross_val_score(model, X, y, cv=3, scoring='r2')
        cv_scores.append(scores.mean())
    
    bars = ax4.bar(models, cv_scores)
    ax4.set_title('Cross-Validation Performance', fontweight='bold')
    ax4.set_ylabel('Mean CV R² Score')
    ax4.tick_params(axis='x', rotation=45)
    
    # Color bars by performance
    for i, bar in enumerate(bars):
        color = 'green' if cv_scores[i] > 0 else 'red'
        bar.set_color(color)
        bar.set_alpha(0.7)
    
    plt.tight_layout()
    plt.savefig('/Users/evertondennis/Desktop/W 2/overfitting_prevention_techniques.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def generate_practical_recommendations():
    """Generate practical recommendations for overfitting prevention"""
    print(f"\n" + "="*80)
    print("PRACTICAL OVERFITTING PREVENTION RECOMMENDATIONS")
    print("="*80)
    
    print(f"\n🎯 IMMEDIATE ACTIONS (for current dataset):")
    print(f"   1. ✅ Use regularization (Ridge/Lasso) with α ≥ 1.0")
    print(f"   2. ✅ Limit features to 2-3 most important ones")
    print(f"   3. ✅ Use Leave-One-Out cross-validation")
    print(f"   4. ✅ Report confidence intervals, not point estimates")
    print(f"   5. ✅ Focus on descriptive rather than predictive analysis")
    
    print(f"\n📈 MEDIUM-TERM SOLUTIONS:")
    print(f"   1. Collect data for 20+ more political leaders")
    print(f"   2. Include historical election data (2015, 2017, 2019)")
    print(f"   3. Add regional/local politicians to dataset")
    print(f"   4. Implement bootstrap confidence intervals")
    print(f"   5. Use ensemble methods with regularization")
    
    print(f"\n🚀 LONG-TERM STRATEGIES:")
    print(f"   1. Build comprehensive political sentiment database")
    print(f"   2. Implement real-time data collection pipeline")
    print(f"   3. Develop domain-specific feature engineering")
    print(f"   4. Create synthetic data generation models")
    print(f"   5. Establish external validation datasets")
    
    print(f"\n⚠️ RED FLAGS TO AVOID:")
    print(f"   • R² > 0.9 with small samples (likely overfitting)")
    print(f"   • Perfect training accuracy with poor validation")
    print(f"   • More features than samples")
    print(f"   • Complex models without regularization")
    print(f"   • No cross-validation or improper CV")
    
    print(f"\n✅ VALIDATION CHECKLIST:")
    print(f"   □ Sample size ≥ 10x number of features")
    print(f"   □ Cross-validation R² within 0.1 of training R²")
    print(f"   □ Regularization parameter tuned via CV")
    print(f"   □ Feature selection based on domain knowledge")
    print(f"   □ Model complexity appropriate for sample size")
    print(f"   □ Confidence intervals reported for all estimates")

def main():
    """Main overfitting prevention guide"""
    # Demonstrate the problem
    X, y = demonstrate_overfitting_problem()
    
    # Show prevention techniques
    optimal_alpha = technique_1_regularization(X, y)
    X_selected, selected_features = technique_2_feature_selection(X, y)
    technique_3_cross_validation_strategies(X, y)
    technique_4_ensemble_methods(X, y)
    technique_5_data_strategies()
    
    # Create visualizations
    create_overfitting_visualizations()
    
    # Generate recommendations
    generate_practical_recommendations()
    
    print(f"\n🎯 OVERFITTING PREVENTION GUIDE COMPLETE")
    print(f"Comprehensive techniques and practical recommendations provided.")

if __name__ == "__main__":
    main()
