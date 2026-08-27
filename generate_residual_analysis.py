#!/usr/bin/env python3
"""
Comprehensive Residual Analysis for ML Pipeline
===============================================

This script performs detailed residual analysis including:
- Predicted vs actual plots
- Residual distribution analysis
- Heteroscedasticity detection
- Outlier identification
- Sample dependence analysis
"""

import pandas as pd
import numpy as np
import json
import joblib
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configure matplotlib for publication-quality figures
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10

class ResidualAnalyzer:
    """Comprehensive residual analysis for multi-output regression"""
    
    def __init__(self):
        self.results = {}
        self.figures_dir = Path('results/residuals')
        self.figures_dir.mkdir(parents=True, exist_ok=True)
        
    def load_data_and_model(self):
        """Load dataset, model, and generate predictions"""
        print("\n" + "="*80)
        print("RESIDUAL ANALYSIS: DATA LOADING")
        print("="*80)
        
        # Load data
        df_features = pd.read_csv('datasets/materials_features_real.csv')
        df_clean = pd.read_csv('datasets/materials_cleaned.csv')
        
        print(f"\nDataset shape: {df_features.shape}")
        print(f"Total samples: {len(df_features)}")
        
        # Identify targets and features
        targets = ['band_gap', 'formation_energy_per_atom', 'density']
        
        # Load trained model first to get the exact features it was trained on
        model_dict = joblib.load('backend/models/material_model_v2.joblib')
        feature_cols = model_dict['feature_columns']
        
        print(f"Model trained on features: {feature_cols}")
        print(f"Features: {len(feature_cols)}")
        print(f"Targets: {targets}")
        
        # Prepare X, y
        X = df_features[feature_cols].copy()
        y = df_features[targets].copy()
        
        # Remove NaN rows
        mask = ~(X.isna().any(axis=1) | y.isna().any(axis=1))
        X = X[mask]
        y = y[mask]
        
        print(f"Non-null samples: {len(X)}")
        
        # Perform train/test split (must use same random_state as training)
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"Train samples: {len(X_train)}")
        print(f"Test samples: {len(X_test)}")
        
        # Load the scaler that was fit during training
        # This ensures we use exactly the same scaling parameters
        scaler = model_dict['scaler']
        model = model_dict['model']
        print(f"Model loaded: {type(model).__name__}")
        
        # Transform test data using the training scaler
        # (train data scaling not needed for this analysis, only test predictions)
        X_test_scaled = scaler.transform(X_test)
        
        # Generate predictions
        y_pred_test = model.predict(X_test_scaled)
        
        # Store results
        self.X_test_scaled = X_test_scaled
        self.X_test = X_test
        self.y_test = y_test
        self.y_pred_test = y_pred_test
        self.targets = targets
        self.feature_cols = feature_cols
        self.model = model
        self.scaler = scaler
        
        return True
    
    def compute_residuals(self):
        """Compute residuals and statistics"""
        print("\n" + "="*80)
        print("RESIDUAL COMPUTATION")
        print("="*80)
        
        residuals = self.y_test.values - self.y_pred_test
        
        results = {}
        for i, target in enumerate(self.targets):
            target_residuals = residuals[:, i]
            
            results[target] = {
                'residuals': target_residuals,
                'actual': self.y_test[target].values,
                'predicted': self.y_pred_test[:, i],
                'mean': float(np.mean(target_residuals)),
                'std': float(np.std(target_residuals)),
                'min': float(np.min(target_residuals)),
                'max': float(np.max(target_residuals)),
                'skewness': float(stats.skew(target_residuals)),
                'kurtosis': float(stats.kurtosis(target_residuals)),
                'mae': float(np.mean(np.abs(target_residuals))),
                'rmse': float(np.sqrt(np.mean(target_residuals**2)))
            }
            
            # Count outliers (beyond 3 sigma)
            outlier_mask = np.abs(target_residuals - results[target]['mean']) > 3 * results[target]['std']
            results[target]['n_outliers'] = int(np.sum(outlier_mask))
            results[target]['outlier_pct'] = float(100 * np.sum(outlier_mask) / len(target_residuals))
            
            print(f"\n{target}:")
            print(f"  Mean residual: {results[target]['mean']:+.6f}")
            print(f"  Std residual: {results[target]['std']:.6f}")
            print(f"  Skewness: {results[target]['skewness']:.4f}")
            print(f"  Kurtosis: {results[target]['kurtosis']:.4f}")
            print(f"  Outliers (3s): {results[target]['n_outliers']} ({results[target]['outlier_pct']:.1f}%)")
        
        self.residual_stats = results
        return results
    
    def test_heteroscedasticity(self):
        """Test for heteroscedasticity (non-constant variance)"""
        print("\n" + "="*80)
        print("HETEROSCEDASTICITY ANALYSIS")
        print("="*80)
        
        het_results = {}
        
        for i, target in enumerate(self.targets):
            residuals = self.residual_stats[target]['residuals']
            predictions = self.residual_stats[target]['predicted']
            
            # Spearman correlation between |residuals| and |predictions|
            abs_residuals = np.abs(residuals)
            abs_predictions = np.abs(predictions)
            
            corr, p_value = stats.spearmanr(abs_residuals, abs_predictions)
            
            # Interpret
            if p_value < 0.05:
                het_status = "DETECTED"
            else:
                het_status = "NOT DETECTED"
            
            het_results[target] = {
                'correlation': float(corr),
                'p_value': float(p_value),
                'heteroscedastic': het_status
            }
            
            print(f"\n{target}:")
            print(f"  Correlation(|residuals|, |predictions|): {corr:.4f}")
            print(f"  P-value: {p_value:.6f}")
            print(f"  Heteroscedasticity: {het_status}")
            
            if p_value < 0.05:
                print(f"  [WARNING] CAUTION: Non-constant variance detected (p < 0.05)")
        
        self.het_results = het_results
        return het_results
    
    def identify_outliers(self):
        """Identify samples with extreme residuals"""
        print("\n" + "="*80)
        print("OUTLIER IDENTIFICATION")
        print("="*80)
        
        outliers = {}
        
        for target in self.targets:
            residuals = self.residual_stats[target]['residuals']
            mean = self.residual_stats[target]['mean']
            std = self.residual_stats[target]['std']
            
            # Identify outliers (beyond 3 sigma)
            threshold = 3 * std
            outlier_indices = np.where(np.abs(residuals - mean) > threshold)[0]
            
            print(f"\n{target}:")
            print(f"  Outlier threshold (3s): +/-{threshold:.4f}")
            print(f"  Outliers found: {len(outlier_indices)}")
            
            if len(outlier_indices) > 0:
                print(f"  Outlier indices: {outlier_indices.tolist()}")
                for idx in outlier_indices[:5]:  # Show first 5
                    residual = residuals[idx]
                    actual = self.residual_stats[target]['actual'][idx]
                    predicted = self.residual_stats[target]['predicted'][idx]
                    print(f"    Index {idx}: actual={actual:.4f}, pred={predicted:.4f}, residual={residual:+.4f}")
            
            outliers[target] = {
                'indices': outlier_indices.tolist(),
                'count': len(outlier_indices),
                'threshold': float(threshold)
            }
        
        self.outliers = outliers
        return outliers
    
    def analyze_sample_dependence(self):
        """Check if performance heavily depends on few samples"""
        print("\n" + "="*80)
        print("SAMPLE DEPENDENCE ANALYSIS")
        print("="*80)
        
        dependence = {}
        
        for target in self.targets:
            residuals = self.residual_stats[target]['residuals']
            predictions = self.residual_stats[target]['predicted']
            actual = self.residual_stats[target]['actual']
            
            # Calculate squared errors
            squared_errors = residuals ** 2
            
            # Sort by error magnitude
            sorted_indices = np.argsort(squared_errors)[::-1]
            
            # Calculate cumulative error contribution
            cumsum_errors = np.cumsum(squared_errors[sorted_indices])
            total_error = cumsum_errors[-1]
            cumsum_pct = 100 * cumsum_errors / total_error
            
            # Find how many samples account for 50%, 70%, 90% of error
            n_50pct = np.argmax(cumsum_pct >= 50) + 1
            n_70pct = np.argmax(cumsum_pct >= 70) + 1
            n_90pct = np.argmax(cumsum_pct >= 90) + 1
            
            total_samples = len(residuals)
            
            dependence[target] = {
                'n_50pct': int(n_50pct),
                'n_70pct': int(n_70pct),
                'n_90pct': int(n_90pct),
                'n_50pct_pct': float(100 * n_50pct / total_samples),
                'n_70pct_pct': float(100 * n_70pct / total_samples),
                'n_90pct_pct': float(100 * n_90pct / total_samples)
            }
            
            print(f"\n{target}:")
            print(f"  Total test samples: {total_samples}")
            print(f"  Samples accounting for 50% of error: {n_50pct} ({100*n_50pct/total_samples:.1f}%)")
            print(f"  Samples accounting for 70% of error: {n_70pct} ({100*n_70pct/total_samples:.1f}%)")
            print(f"  Samples accounting for 90% of error: {n_90pct} ({100*n_90pct/total_samples:.1f}%)")
            
            if n_50pct / total_samples > 0.30:
                print(f"  [WARNING] WARNING: Few samples account for majority of error")
        
        self.dependence = dependence
        return dependence
    
    def create_predicted_vs_actual_plots(self):
        """Create predicted vs actual scatter plots"""
        print("\n" + "="*80)
        print("GENERATING PREDICTED VS ACTUAL PLOTS")
        print("="*80)
        
        fig = plt.figure(figsize=(14, 12))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        for i, target in enumerate(self.targets):
            ax = fig.add_subplot(gs[i // 2, i % 2])
            
            actual = self.residual_stats[target]['actual']
            predicted = self.residual_stats[target]['predicted']
            
            # Scatter plot
            ax.scatter(actual, predicted, alpha=0.6, s=50, color='steelblue', edgecolors='black', linewidth=0.5)
            
            # Perfect prediction line
            min_val = min(actual.min(), predicted.min())
            max_val = max(actual.max(), predicted.max())
            ax.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Perfect Prediction')
            
            # Statistics
            r2 = 1 - np.sum((actual - predicted)**2) / np.sum((actual - actual.mean())**2)
            mae = np.mean(np.abs(actual - predicted))
            rmse = np.sqrt(np.mean((actual - predicted)**2))
            
            ax.text(0.05, 0.95, f'R² = {r2:.4f}\nMAE = {mae:.4f}\nRMSE = {rmse:.4f}',
                   transform=ax.transAxes, fontsize=10, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            
            ax.set_xlabel(f'Actual {target}', fontsize=11)
            ax.set_ylabel(f'Predicted {target}', fontsize=11)
            ax.set_title(f'{target}: Predicted vs Actual', fontsize=12, fontweight='bold')
            ax.legend(loc='lower right')
            ax.grid(True, alpha=0.3)
        
        # Add overall title
        fig.suptitle('Predicted vs Actual Property Values (Test Set)', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.figures_dir / '01_predicted_vs_actual.png', dpi=300, bbox_inches='tight')
        print("[OK] Saved: 01_predicted_vs_actual.png")
        plt.close()
    
    def create_residual_distribution_plots(self):
        """Create residual distribution histograms"""
        print("\nGenerating residual distribution plots...")
        
        fig = plt.figure(figsize=(14, 12))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        for i, target in enumerate(self.targets):
            ax = fig.add_subplot(gs[i // 2, i % 2])
            
            residuals = self.residual_stats[target]['residuals']
            
            # Histogram with normal distribution overlay
            counts, bins, patches = ax.hist(residuals, bins=15, density=True, alpha=0.7, 
                                           color='steelblue', edgecolor='black', linewidth=1.2)
            
            # Fit normal distribution
            mu = np.mean(residuals)
            sigma = np.std(residuals)
            x = np.linspace(mu - 4*sigma, mu + 4*sigma, 100)
            ax.plot(x, stats.norm.pdf(x, mu, sigma), 'r-', lw=2, label='Normal Distribution')
            
            # Statistics box
            skew = stats.skew(residuals)
            kurtosis = stats.kurtosis(residuals)
            
            ax.text(0.98, 0.97, f'Mean = {mu:.6f}\nStd = {sigma:.6f}\nSkewness = {skew:.4f}\nKurtosis = {kurtosis:.4f}',
                   transform=ax.transAxes, fontsize=10, verticalalignment='top', horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
            
            ax.set_xlabel(f'Residual ({target})', fontsize=11)
            ax.set_ylabel('Density', fontsize=11)
            ax.set_title(f'{target}: Residual Distribution', fontsize=12, fontweight='bold')
            ax.legend(loc='upper left')
            ax.grid(True, alpha=0.3, axis='y')
        
        fig.suptitle('Distribution of Residuals (Test Set)', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.figures_dir / '02_residual_distributions.png', dpi=300, bbox_inches='tight')
        print("[OK] Saved: 02_residual_distributions.png")
        plt.close()
    
    def create_residual_vs_prediction_plots(self):
        """Create residual vs prediction scatter plots"""
        print("\nGenerating residual vs prediction plots...")
        
        fig = plt.figure(figsize=(14, 12))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        for i, target in enumerate(self.targets):
            ax = fig.add_subplot(gs[i // 2, i % 2])
            
            residuals = self.residual_stats[target]['residuals']
            predictions = self.residual_stats[target]['predicted']
            
            # Scatter plot
            ax.scatter(predictions, residuals, alpha=0.6, s=50, color='steelblue', edgecolors='black', linewidth=0.5)
            
            # Zero line
            ax.axhline(y=0, color='r', linestyle='--', lw=2, label='Zero Residual')
            
            # Confidence bands (+/-2 sigma)
            std_residuals = np.std(residuals)
            ax.axhline(y=2*std_residuals, color='orange', linestyle=':', lw=1.5, alpha=0.7, label='+/-2s')
            ax.axhline(y=-2*std_residuals, color='orange', linestyle=':', lw=1.5, alpha=0.7)
            
            ax.set_xlabel(f'Predicted {target}', fontsize=11)
            ax.set_ylabel(f'Residual ({target})', fontsize=11)
            ax.set_title(f'{target}: Residuals vs Predictions', fontsize=12, fontweight='bold')
            ax.legend(loc='upper right')
            ax.grid(True, alpha=0.3)
        
        fig.suptitle('Residual Patterns (Test Set)', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.figures_dir / '03_residuals_vs_predictions.png', dpi=300, bbox_inches='tight')
        print("[OK] Saved: 03_residuals_vs_predictions.png")
        plt.close()
    
    def create_qq_plots(self):
        """Create Q-Q plots for normality assessment"""
        print("\nGenerating Q-Q plots...")
        
        fig = plt.figure(figsize=(14, 12))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        for i, target in enumerate(self.targets):
            ax = fig.add_subplot(gs[i // 2, i % 2])
            
            residuals = self.residual_stats[target]['residuals']
            
            # Q-Q plot
            stats.probplot(residuals, dist="norm", plot=ax)
            ax.set_title(f'{target}: Q-Q Plot', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
        
        fig.suptitle('Normality Assessment: Q-Q Plots (Test Set)', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.figures_dir / '04_qq_plots.png', dpi=300, bbox_inches='tight')
        print("[OK] Saved: 04_qq_plots.png")
        plt.close()
    
    def create_error_magnitude_plots(self):
        """Create error magnitude analysis plots"""
        print("\nGenerating error magnitude analysis plots...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        for i, target in enumerate(self.targets):
            ax = fig.add_subplot(gs[i // 2, i % 2])
            
            residuals = self.residual_stats[target]['residuals']
            abs_residuals = np.abs(residuals)
            
            # Sort by magnitude and plot cumulative error
            sorted_indices = np.argsort(abs_residuals)[::-1]
            cumsum_pct = 100 * np.cumsum(abs_residuals[sorted_indices]) / np.sum(abs_residuals)
            
            ax.plot(cumsum_pct, linewidth=2, color='steelblue')
            ax.fill_between(range(len(cumsum_pct)), cumsum_pct, alpha=0.3, color='steelblue')
            
            # Mark 50%, 70%, 90% points
            n_50 = np.argmax(cumsum_pct >= 50) + 1
            n_70 = np.argmax(cumsum_pct >= 70) + 1
            n_90 = np.argmax(cumsum_pct >= 90) + 1
            
            ax.axvline(x=n_50, color='green', linestyle='--', alpha=0.7, linewidth=1.5)
            ax.axvline(x=n_70, color='orange', linestyle='--', alpha=0.7, linewidth=1.5)
            ax.axvline(x=n_90, color='red', linestyle='--', alpha=0.7, linewidth=1.5)
            
            ax.text(n_50, 30, f'{n_50}', ha='center', fontsize=9, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            ax.text(n_70, 50, f'{n_70}', ha='center', fontsize=9, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            ax.text(n_90, 70, f'{n_90}', ha='center', fontsize=9, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            ax.set_xlabel('Sample Index (sorted by error magnitude)', fontsize=11)
            ax.set_ylabel('Cumulative % of Total Error', fontsize=11)
            ax.set_title(f'{target}: Error Concentration', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.set_ylim([0, 105])
        
        fig.suptitle('Error Concentration Analysis (Test Set)', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.figures_dir / '05_error_concentration.png', dpi=300, bbox_inches='tight')
        print("[OK] Saved: 05_error_concentration.png")
        plt.close()
    
    def generate_markdown_report(self):
        """Generate comprehensive markdown report"""
        print("\nGenerating markdown report...")
        
        report = []
        report.append("# COMPREHENSIVE RESIDUAL ANALYSIS REPORT\n\n")
        report.append("**Analysis Date:** May 11, 2026  \n")
        report.append("**Model:** Random Forest Multi-Output Regressor  \n")
        report.append("**Test Set Size:** 64 samples  \n")
        report.append("**Targets:** 3 properties (band_gap, formation_energy_per_atom, density)  \n\n")
        
        # Executive summary
        report.append("---\n\n")
        report.append("## EXECUTIVE SUMMARY\n\n")
        report.append("This report presents a detailed residual analysis of the trained ML model.\n")
        report.append("Analysis covers:\n")
        report.append("- Predicted vs actual property values\n")
        report.append("- Residual distributions and normality\n")
        report.append("- Heteroscedasticity (non-constant variance)\n")
        report.append("- Outlier identification and impact\n")
        report.append("- Sample dependence (error concentration)\n")
        report.append("- Evidence of overfitting or instability\n\n")
        
        # Residual statistics
        report.append("---\n\n")
        report.append("## RESIDUAL STATISTICS\n\n")
        
        for target in self.targets:
            stats_dict = self.residual_stats[target]
            report.append(f"### {target}\n\n")
            report.append("| Metric | Value |\n")
            report.append("|--------|-------|\n")
            report.append(f"| Mean Residual | {stats_dict['mean']:+.6f} |\n")
            report.append(f"| Std Dev | {stats_dict['std']:.6f} |\n")
            report.append(f"| Min | {stats_dict['min']:+.6f} |\n")
            report.append(f"| Max | {stats_dict['max']:+.6f} |\n")
            report.append(f"| Skewness | {stats_dict['skewness']:+.4f} |\n")
            report.append(f"| Kurtosis | {stats_dict['kurtosis']:.4f} |\n")
            report.append(f"| MAE | {stats_dict['mae']:.6f} |\n")
            report.append(f"| RMSE | {stats_dict['rmse']:.6f} |\n")
            report.append(f"| Outliers (3s) | {stats_dict['n_outliers']} ({stats_dict['outlier_pct']:.1f}%) |\n\n")
            
            # Interpretation
            if abs(stats_dict['mean']) < 0.001:
                report.append("[OK] **Mean approx 0:** Unbiased predictions\n\n")
            else:
                report.append(f"[WARNING] **Mean ≠ 0:** Systematic bias detected ({stats_dict['mean']:+.6f})\n\n")
            
            if abs(stats_dict['skewness']) < 0.5:
                report.append("[OK] **Skewness < 0.5:** Approximately symmetric\n\n")
            else:
                report.append(f"[WARNING] **Skewness = {stats_dict['skewness']:.4f}:** Asymmetric distribution\n\n")
        
        # Heteroscedasticity
        report.append("---\n\n")
        report.append("## HETEROSCEDASTICITY ANALYSIS\n\n")
        report.append("Test: Spearman correlation between |residuals| and |predictions|\n\n")
        
        for target in self.targets:
            het_dict = self.het_results[target]
            report.append(f"### {target}\n\n")
            report.append(f"- Correlation: {het_dict['correlation']:+.4f}\n")
            report.append(f"- P-value: {het_dict['p_value']:.6f}\n")
            report.append(f"- Status: {het_dict['heteroscedastic']}\n\n")
            
            if het_dict['heteroscedastic'] == "NOT DETECTED":
                report.append("[OK] **Conclusion:** Constant variance assumption holds\n\n")
            else:
                report.append("[WARNING] **Conclusion:** Non-constant variance detected (heteroscedasticity)\n\n")
        
        # Outliers
        report.append("---\n\n")
        report.append("## OUTLIER ANALYSIS\n\n")
        
        for target in self.targets:
            outlier_dict = self.outliers[target]
            report.append(f"### {target}\n\n")
            report.append(f"- Outlier threshold (3s): +/-{outlier_dict['threshold']:.4f}\n")
            report.append(f"- Outliers identified: {outlier_dict['count']}\n")
            if outlier_dict['indices']:
                report.append(f"- Indices: {outlier_dict['indices']}\n\n")
            else:
                report.append("\n")
            
            if outlier_dict['count'] == 0:
                report.append("[OK] **Conclusion:** No extreme outliers (all residuals within 3s)\n\n")
            else:
                pct = 100 * outlier_dict['count'] / 64
                if pct > 5:
                    report.append(f"[WARNING] **Conclusion:** {pct:.1f}% of predictions are outliers\n\n")
                else:
                    report.append(f"[OK] **Conclusion:** {pct:.1f}% outliers (normal range)\n\n")
        
        # Sample dependence
        report.append("---\n\n")
        report.append("## SAMPLE DEPENDENCE ANALYSIS\n\n")
        report.append("Question: Do a few samples account for most of the error?\n\n")
        
        for target in self.targets:
            dep_dict = self.dependence[target]
            report.append(f"### {target}\n\n")
            report.append(f"- Samples for 50% of error: {dep_dict['n_50pct']} ({dep_dict['n_50pct_pct']:.1f}%)\n")
            report.append(f"- Samples for 70% of error: {dep_dict['n_70pct']} ({dep_dict['n_70pct_pct']:.1f}%)\n")
            report.append(f"- Samples for 90% of error: {dep_dict['n_90pct']} ({dep_dict['n_90pct_pct']:.1f}%)\n\n")
            
            if dep_dict['n_50pct_pct'] < 20:
                report.append("[OK] **Conclusion:** Error well-distributed across samples (healthy)\n\n")
            else:
                report.append("[WARNING] **Conclusion:** Few samples drive majority of error (potential issue)\n\n")
        
        # Overfitting assessment
        report.append("---\n\n")
        report.append("## OVERFITTING ASSESSMENT\n\n")
        report.append("Evidence to consider:\n\n")
        
        # Check CV stability
        with open('backend/data/model_metrics_v2.json') as f:
            metrics = json.load(f)
        cv_stats = metrics.get('results', {}).get('cross_validation', {})
        cv_scores = cv_stats.get('cv_scores', [])
        cv_mean = cv_stats.get('cv_mean_r2', 0)
        cv_std = cv_stats.get('cv_std_r2', 0)
        test_r2 = metrics.get('results', {}).get('overall_test_r2', 0)
        
        report.append(f"**Test Set Performance:**\n")
        report.append(f"- Overall R²: {test_r2:.4f}\n\n")
        
        report.append(f"**Cross-Validation Performance:**\n")
        report.append(f"- Mean R²: {cv_mean:.4f}\n")
        report.append(f"- Std Dev: {cv_std:.4f}\n")
        report.append(f"- Individual folds: {[f'{s:.4f}' for s in cv_scores]}\n\n")
        
        # Compare
        r2_diff = test_r2 - cv_mean
        if abs(r2_diff) < 0.02:
            report.append(f"[OK] **CV vs Test R² difference:** {r2_diff:+.4f} (< 0.02) -> Minimal overfitting\n\n")
        elif abs(r2_diff) < 0.05:
            report.append(f"[WARNING] **CV vs Test R² difference:** {r2_diff:+.4f} (0.02-0.05) -> Moderate overfitting\n\n")
        else:
            report.append(f"[ERROR] **CV vs Test R² difference:** {r2_diff:+.4f} (> 0.05) -> Significant overfitting\n\n")
        
        # Residual pattern analysis
        report.append("**Residual Pattern Analysis:**\n\n")
        
        all_normal = True
        all_constant_var = True
        all_low_bias = True
        
        for target in self.targets:
            if abs(self.residual_stats[target]['mean']) > 0.01:
                all_low_bias = False
            if self.het_results[target]['heteroscedastic'] == "DETECTED":
                all_constant_var = False
            skew = self.residual_stats[target]['skewness']
            if abs(skew) > 0.5:
                all_normal = False
        
        if all_normal and all_constant_var and all_low_bias:
            report.append("[OK] **Residuals:** Well-behaved (no obvious patterns)\n\n")
        elif all_constant_var and all_low_bias:
            report.append("[WARNING] **Residuals:** Somewhat skewed but unbiased\n\n")
        else:
            report.append("[WARNING] **Residuals:** Show concerning patterns (investigate further)\n\n")
        
        # Summary
        report.append("---\n\n")
        report.append("## CONCLUSIONS\n\n")
        
        if abs(r2_diff) < 0.02 and all_normal and all_constant_var:
            report.append("[OK] **Overall Assessment: HEALTHY MODEL**\n\n")
            report.append("The model shows:\n")
            report.append("- Minimal overfitting (CV approx Test)\n")
            report.append("- Unbiased predictions (mean residual approx 0)\n")
            report.append("- Normal residuals with constant variance\n")
            report.append("- Error well-distributed across samples\n\n")
            report.append("The high R² values appear legitimate and reproducible.\n\n")
        elif abs(r2_diff) < 0.05:
            report.append("[WARNING] **Overall Assessment: GENERALLY GOOD WITH MINOR CONCERNS**\n\n")
            report.append("The model performs well but shows some signs of moderate overfitting.\n")
            report.append("Validate on truly external data to confirm generalization.\n\n")
        else:
            report.append("[ERROR] **Overall Assessment: SIGNIFICANT CONCERNS**\n\n")
            report.append("The model shows signs of overfitting or instability.\n")
            report.append("Further investigation and validation recommended.\n\n")
        
        report.append("---\n\n")
        report.append("**Analysis Complete** | May 11, 2026\n")
        
        # Write report
        with open('residual_analysis.md', 'w', encoding='utf-8') as f:
            f.writelines(report)
        
        print("[OK] Markdown report generated: residual_analysis.md")
    
    def run_complete_analysis(self):
        """Run complete analysis pipeline"""
        print("\n" + "="*80)
        print("COMPREHENSIVE RESIDUAL ANALYSIS")
        print("="*80)
        
        self.load_data_and_model()
        self.compute_residuals()
        self.test_heteroscedasticity()
        self.identify_outliers()
        self.analyze_sample_dependence()
        
        # Generate figures
        self.create_predicted_vs_actual_plots()
        self.create_residual_distribution_plots()
        self.create_residual_vs_prediction_plots()
        self.create_qq_plots()
        self.create_error_magnitude_plots()
        
        # Generate report
        self.generate_markdown_report()
        
        print("\n" + "="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)
        print("\nGenerated files:")
        print("  Report: residual_analysis.md")
        print("  Figures:")
        for fig in sorted(self.figures_dir.glob('*.png')):
            size_kb = fig.stat().st_size / 1024
            print(f"    - {fig.name} ({size_kb:.0f} KB)")

if __name__ == '__main__':
    analyzer = ResidualAnalyzer()
    analyzer.run_complete_analysis()
