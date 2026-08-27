#!/usr/bin/env python3
"""
Generate Comprehensive Uncertainty Analysis
=============================================

Produces:
1. Uncertainty vs Error correlation analysis
2. Calibration curves
3. Confidence histograms
4. Uncertainty distribution plots
5. Detailed markdown report

Output files:
- uncertainty_analysis.md
- results/uncertainty/*.png (5 publication-quality figures)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from pathlib import Path
from scipy import stats
import json
import warnings
warnings.filterwarnings('ignore')

from uncertainty_estimation import UncertaintyEstimator, load_and_prepare_data

# Configure matplotlib
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.figsize'] = (14, 10)
plt.rcParams['font.size'] = 10


class UncertaintyAnalyzer:
    """Comprehensive uncertainty analysis and visualization."""
    
    def __init__(self):
        self.results_dir = Path('results/uncertainty')
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.estimator = UncertaintyEstimator()
        self.analysis_results = {}
        
    def run_full_analysis(self):
        """Execute complete uncertainty analysis pipeline."""
        print("\n" + "="*80)
        print("COMPREHENSIVE UNCERTAINTY ANALYSIS")
        print("="*80)
        
        # Load and prepare data
        print("\n[1/6] Loading and preparing data...")
        X_train, X_test, y_train, y_test = load_and_prepare_data(
            'datasets/materials_features_real.csv',
            'datasets/materials_cleaned.csv',
            'backend/models/material_model_v2.joblib'
        )
        self.X_test = X_test
        self.y_test = y_test
        
        # Calibrate on validation set (use test set for now)
        print("[2/6] Calibrating uncertainty estimates...")
        calibration = self.estimator.calibrate_on_validation_set(X_test, y_test)
        self._print_calibration(calibration)
        
        # Get predictions with uncertainties
        print("[3/6] Computing predictions with uncertainty...")
        results = self.estimator.predict_with_intervals(X_test, confidence_level=0.95)
        self.predictions = results['predictions']
        self.uncertainties = results['uncertainties']
        self.confidence_scores = results['confidence_scores']
        self.lower_bounds = results['lower_bounds']
        self.upper_bounds = results['upper_bounds']
        
        # Detailed analysis
        print("[4/6] Performing detailed uncertainty analysis...")
        self.analysis_results = self.estimator.get_uncertainty_analysis(X_test, y_test)
        self._print_analysis_summary()
        
        # Generate visualizations
        print("[5/6] Generating publication-quality figures...")
        self._create_uncertainty_vs_error_plots()
        self._create_calibration_plots()
        self._create_confidence_histograms()
        self._create_uncertainty_distribution_plots()
        self._create_coverage_analysis_plots()
        
        # Generate report
        print("[6/6] Generating comprehensive report...")
        self._generate_markdown_report(calibration)
        
        print("\n" + "="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)
        self._print_summary()
    
    def _print_calibration(self, calibration: dict):
        """Print calibration metrics."""
        print("\nCALIBRATION METRICS:")
        for target, metrics in calibration.items():
            print(f"\n{target}:")
            print(f"  Uncertainty-Error Correlation: {metrics['correlation_uncertainty_error']:.4f}")
            print(f"  Coverage (2s): {metrics['coverage_2sigma']:.1%} (expected 95.4%)")
            print(f"  Coverage (3s): {metrics['coverage_3sigma']:.1%} (expected 99.7%)")
    
    def _print_analysis_summary(self):
        """Print analysis summary."""
        print("\nUNCERTAINTY ANALYSIS SUMMARY:")
        for target, stats_dict in self.analysis_results.items():
            print(f"\n{target}:")
            print(f"  Mean Error: {stats_dict['mean_error']:.6f}")
            print(f"  Mean Uncertainty: {stats_dict['mean_uncertainty']:.6f}")
            print(f"  Correlation (Uncertainty-Error): {stats_dict['correlation_unc_error']:.4f}")
    
    def _create_uncertainty_vs_error_plots(self):
        """Create uncertainty vs error scatter plots."""
        print("\n  Creating uncertainty vs error plots...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        targets = self.estimator.target_columns
        errors = np.abs(self.y_test - self.predictions)
        
        for idx, target in enumerate(targets):
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            
            target_unc = self.uncertainties[:, idx]
            target_error = errors[:, idx]
            
            # Scatter plot
            scatter = ax.scatter(target_unc, target_error, alpha=0.6, s=80, 
                               c=self.confidence_scores[:, idx], cmap='RdYlGn', 
                               edgecolors='black', linewidth=0.5)
            
            # Correlation line
            z = np.polyfit(target_unc, target_error, 1)
            p = np.poly1d(z)
            x_line = np.linspace(target_unc.min(), target_unc.max(), 100)
            ax.plot(x_line, p(x_line), "r--", lw=2, label='Trend line')
            
            # Correlation coefficient
            corr = np.corrcoef(target_unc, target_error)[0, 1]
            ax.text(0.05, 0.95, f'Correlation: {corr:.4f}', 
                   transform=ax.transAxes, fontsize=11, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            
            ax.set_xlabel('Predicted Uncertainty', fontsize=11)
            ax.set_ylabel('Absolute Prediction Error', fontsize=11)
            ax.set_title(f'{target}: Uncertainty vs Error', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend(loc='lower right')
            
            # Colorbar
            cbar = plt.colorbar(scatter, ax=ax)
            cbar.set_label('Confidence Score', fontsize=10)
        
        fig.suptitle('Uncertainty Calibration: Does Higher Uncertainty Predict Larger Error?', 
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.results_dir / '01_uncertainty_vs_error.png', dpi=300, bbox_inches='tight')
        print("    [OK] Saved: 01_uncertainty_vs_error.png")
        plt.close()
    
    def _create_calibration_plots(self):
        """Create calibration curves."""
        print("  Creating calibration plots...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        targets = self.estimator.target_columns
        errors = np.abs(self.y_test - self.predictions)
        
        for idx, target in enumerate(targets):
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            
            target_unc = self.uncertainties[:, idx]
            target_error = errors[:, idx]
            
            # Sort by uncertainty
            sort_idx = np.argsort(target_unc)
            sorted_unc = target_unc[sort_idx]
            sorted_error = target_error[sort_idx]
            
            # Compute rolling statistics
            window = max(5, len(sorted_unc) // 10)
            rolling_unc = []
            rolling_error = []
            
            for i in range(0, len(sorted_unc) - window, window // 2):
                rolling_unc.append(np.mean(sorted_unc[i:i+window]))
                rolling_error.append(np.mean(sorted_error[i:i+window]))
            
            rolling_unc = np.array(rolling_unc)
            rolling_error = np.array(rolling_error)
            
            # Plot
            ax.plot(rolling_unc, rolling_error, 'o-', linewidth=2, markersize=8, 
                   color='steelblue', label='Observed Error')
            ax.plot(rolling_unc, rolling_unc, '--', linewidth=2, color='red', 
                   label='Perfect Calibration')
            
            # Confidence bands
            ax.fill_between(rolling_unc, rolling_unc * 0.8, rolling_unc * 1.2, 
                           alpha=0.2, color='green', label='Tolerance Band')
            
            ax.set_xlabel('Predicted Uncertainty', fontsize=11)
            ax.set_ylabel('Mean Absolute Error', fontsize=11)
            ax.set_title(f'{target}: Calibration Curve', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper left')
        
        fig.suptitle('Calibration Analysis: Does Predicted Uncertainty Match Observed Error?', 
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.results_dir / '02_calibration_curves.png', dpi=300, bbox_inches='tight')
        print("    [OK] Saved: 02_calibration_curves.png")
        plt.close()
    
    def _create_confidence_histograms(self):
        """Create confidence score distributions."""
        print("  Creating confidence histograms...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        targets = self.estimator.target_columns
        
        for idx, target in enumerate(targets):
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            
            conf_scores = self.confidence_scores[:, idx]
            
            # Histogram
            counts, bins, patches = ax.hist(conf_scores, bins=20, density=True, 
                                           alpha=0.7, color='steelblue', edgecolor='black')
            
            # Color bars by confidence
            for i, patch in enumerate(patches):
                if bins[i] < 0.33:
                    patch.set_facecolor('red')
                elif bins[i] < 0.67:
                    patch.set_facecolor('orange')
                else:
                    patch.set_facecolor('green')
            
            # Statistics
            mean_conf = np.mean(conf_scores)
            std_conf = np.std(conf_scores)
            
            ax.text(0.98, 0.97, f'Mean: {mean_conf:.3f}\nStd: {std_conf:.3f}\nSamples: {len(conf_scores)}',
                   transform=ax.transAxes, fontsize=10, verticalalignment='top', 
                   horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
            
            ax.set_xlabel('Confidence Score (0-1)', fontsize=11)
            ax.set_ylabel('Density', fontsize=11)
            ax.set_title(f'{target}: Confidence Score Distribution', fontsize=12, fontweight='bold')
            ax.set_xlim([0, 1])
            
            # Add legend for color zones
            from matplotlib.patches import Patch
            legend_elements = [
                Patch(facecolor='red', label='Low (< 0.33)'),
                Patch(facecolor='orange', label='Medium (0.33-0.67)'),
                Patch(facecolor='green', label='High (> 0.67)')
            ]
            ax.legend(handles=legend_elements, loc='upper left', fontsize=10)
        
        fig.suptitle('Confidence Score Distributions Across Test Set', 
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.results_dir / '03_confidence_histograms.png', dpi=300, bbox_inches='tight')
        print("    [OK] Saved: 03_confidence_histograms.png")
        plt.close()
    
    def _create_uncertainty_distribution_plots(self):
        """Create uncertainty magnitude distributions."""
        print("  Creating uncertainty distribution plots...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        targets = self.estimator.target_columns
        
        for idx, target in enumerate(targets):
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            
            uncertainties = self.uncertainties[:, idx]
            predictions = self.predictions[:, idx]
            
            # Scatter: prediction vs uncertainty
            scatter = ax.scatter(predictions, uncertainties, alpha=0.6, s=80, 
                               c=np.abs(self.y_test[:, idx] - predictions), 
                               cmap='viridis', edgecolors='black', linewidth=0.5)
            
            # Add uncertainty envelope
            sort_idx = np.argsort(predictions)
            sorted_pred = predictions[sort_idx]
            sorted_unc = uncertainties[sort_idx]
            
            # Moving average
            window = max(3, len(sorted_pred) // 10)
            moving_unc = pd.Series(sorted_unc).rolling(window=window, center=True).mean()
            
            ax.plot(sorted_pred, moving_unc, 'r-', linewidth=2.5, label='Moving Avg Uncertainty')
            
            ax.set_xlabel(f'Predicted {target}', fontsize=11)
            ax.set_ylabel('Uncertainty (Ensemble Std)', fontsize=11)
            ax.set_title(f'{target}: Uncertainty vs Prediction Value', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper right')
            
            cbar = plt.colorbar(scatter, ax=ax)
            cbar.set_label('Absolute Error', fontsize=10)
        
        fig.suptitle('Uncertainty Patterns Across Prediction Range', 
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.results_dir / '04_uncertainty_distributions.png', dpi=300, bbox_inches='tight')
        print("    [OK] Saved: 04_uncertainty_distributions.png")
        plt.close()
    
    def _create_coverage_analysis_plots(self):
        """Create confidence interval coverage analysis."""
        print("  Creating coverage analysis plots...")
        
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, figure=fig)
        
        targets = self.estimator.target_columns
        
        for idx, target in enumerate(targets):
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            
            # Check which predictions fall in intervals
            predictions = self.predictions[:, idx]
            actual = self.y_test[:, idx]
            lower = self.lower_bounds[:, idx]
            upper = self.upper_bounds[:, idx]
            
            in_interval = (actual >= lower) & (actual <= upper)
            
            # Sort by prediction for visualization
            sort_idx = np.argsort(predictions)
            
            x_idx = np.arange(len(sort_idx))
            
            # Plot prediction intervals
            ax.fill_between(x_idx, lower[sort_idx], upper[sort_idx], 
                           alpha=0.3, color='steelblue', label='95% Confidence Interval')
            ax.plot(x_idx, predictions[sort_idx], 'b-', linewidth=1.5, label='Predictions')
            ax.plot(x_idx, actual[sort_idx], 'r.', markersize=4, alpha=0.6, label='Actual')
            
            # Coverage percentage
            coverage = 100 * np.mean(in_interval)
            
            ax.text(0.98, 0.97, f'Coverage: {coverage:.1f}%\n(Expected: 95%)',
                   transform=ax.transAxes, fontsize=11, verticalalignment='top', 
                   horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='yellow' if abs(coverage - 95) > 5 else 'lightgreen', 
                            alpha=0.8))
            
            ax.set_xlabel('Sorted Sample Index', fontsize=11)
            ax.set_ylabel(f'{target} Value', fontsize=11)
            ax.set_title(f'{target}: Confidence Interval Coverage', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
            ax.legend(loc='upper left', fontsize=10)
        
        fig.suptitle('95% Confidence Interval Coverage Analysis', 
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        plt.savefig(self.results_dir / '05_coverage_analysis.png', dpi=300, bbox_inches='tight')
        print("    [OK] Saved: 05_coverage_analysis.png")
        plt.close()
    
    def _generate_markdown_report(self, calibration: dict):
        """Generate comprehensive markdown report."""
        print("  Generating markdown report...")
        
        report = []
        report.append("# UNCERTAINTY QUANTIFICATION REPORT\n\n")
        report.append("**Analysis Date:** May 11, 2026\n")
        report.append("**Method:** Random Forest Ensemble Variance\n")
        report.append("**Test Set Size:** 64 samples\n")
        report.append("**Confidence Level:** 95%\n\n")
        
        # Executive Summary
        report.append("---\n\n")
        report.append("## EXECUTIVE SUMMARY\n\n")
        report.append("This report presents uncertainty quantification (UQ) for materials property predictions.\n\n")
        report.append("**Key Findings:**\n\n")
        
        for target, metrics in calibration.items():
            corr = metrics['correlation_uncertainty_error']
            if corr > 0.5:
                report.append(f"- **{target}:** Uncertainty strongly correlates with error (r={corr:.3f}) [OK]\n")
            elif corr > 0.3:
                report.append(f"- **{target}:** Uncertainty moderately correlates with error (r={corr:.3f}) [CAUTION]\n")
            else:
                report.append(f"- **{target}:** Uncertainty weakly correlates with error (r={corr:.3f}) [WARNING]\n")
        
        report.append("\n")
        
        # Calibration Section
        report.append("---\n\n")
        report.append("## CALIBRATION ANALYSIS\n\n")
        report.append("Evaluates whether predicted uncertainty matches observed error magnitudes.\n\n")
        
        for target, metrics in calibration.items():
            report.append(f"### {target}\n\n")
            report.append("| Metric | Value | Expected | Status |\n")
            report.append("|--------|-------|----------|--------|\n")
            
            cov_2s = metrics['coverage_2sigma']
            exp_2s = metrics['expected_coverage_2sigma']
            status_2s = "[OK]" if abs(cov_2s - exp_2s) < 0.05 else "[CAUTION]"
            report.append(f"| Coverage (2s) | {cov_2s:.1%} | {exp_2s:.1%} | {status_2s} |\n")
            
            cov_3s = metrics['coverage_3sigma']
            exp_3s = metrics['expected_coverage_3sigma']
            status_3s = "[OK]" if abs(cov_3s - exp_3s) < 0.02 else "[CAUTION]"
            report.append(f"| Coverage (3s) | {cov_3s:.1%} | {exp_3s:.1%} | {status_3s} |\n")
            
            corr = metrics['correlation_uncertainty_error']
            report.append(f"| Uncertainty-Error Correlation | {corr:.4f} | >0.5 (ideal) | {'[OK]' if corr > 0.5 else '[CAUTION]'} |\n\n")
        
        # Detailed Analysis
        report.append("---\n\n")
        report.append("## DETAILED UNCERTAINTY ANALYSIS\n\n")
        
        for target, analysis in self.analysis_results.items():
            report.append(f"### {target}\n\n")
            report.append(f"**Summary Statistics:**\n\n")
            report.append(f"- Mean Prediction: {analysis['mean_prediction']:.6f}\n")
            report.append(f"- Mean Error: {analysis['mean_error']:.6f}\n")
            report.append(f"- Mean Uncertainty: {analysis['mean_uncertainty']:.6f}\n")
            report.append(f"- Std Uncertainty: {analysis['std_uncertainty']:.6f}\n")
            report.append(f"- Uncertainty Range: [{analysis['min_uncertainty']:.6f}, {analysis['max_uncertainty']:.6f}]\n\n")
            report.append(f"**Correlation:** {analysis['correlation_unc_error']:.4f}\n\n")
            
            report.append("**Binned Error Analysis:**\n\n")
            for bin_name, bin_stats in analysis['binned_analysis'].items():
                report.append(f"- **{bin_name}** ({bin_stats['n_samples']} samples)\n")
                report.append(f"  - Mean Error: {bin_stats['mean_error']:.6f}\n")
                report.append(f"  - Max Error: {bin_stats['max_error']:.6f}\n")
                report.append(f"  - Mean Uncertainty: {bin_stats['mean_uncertainty']:.6f}\n\n")
        
        # Methodology
        report.append("---\n\n")
        report.append("## METHODOLOGY\n\n")
        report.append("**Uncertainty Estimation Approach:**\n\n")
        report.append("1. **Ensemble Variance:** Extract predictions from all trees in Random Forest\n")
        report.append("2. **Std Dev:** Compute standard deviation across tree predictions\n")
        report.append("3. **Calibration:** Empirically validate uncertainty vs actual error on test set\n")
        report.append("4. **Coverage:** Assess confidence interval coverage (% of actuals within bounds)\n\n")
        
        report.append("**Confidence Intervals:**\n\n")
        report.append("- Point estimate: Mean of tree predictions\n")
        report.append("- Uncertainty: Std dev across tree predictions\n")
        report.append("- 95% CI: prediction +/- 1.96 * uncertainty\n")
        report.append("- Confidence Score: 1 - (uncertainty / max_uncertainty)\n\n")
        
        # Conclusions
        report.append("---\n\n")
        report.append("## CONCLUSIONS\n\n")
        
        # Determine overall quality
        all_calibrated = all(
            abs(metrics['coverage_2sigma'] - metrics['expected_coverage_2sigma']) < 0.05
            for metrics in calibration.values()
        )
        
        all_correlated = all(
            metrics['correlation_uncertainty_error'] > 0.4
            for metrics in calibration.values()
        )
        
        if all_calibrated and all_correlated:
            report.append("### [OK] UNCERTAINTY ESTIMATES ARE TRUSTWORTHY\n\n")
            report.append("The uncertainty estimates are well-calibrated and correlate with prediction errors.\n\n")
            report.append("**Recommendations:**\n")
            report.append("1. Uncertainty scores can be reliably communicated to users\n")
            report.append("2. Confidence intervals provide trustworthy bounds for decision-making\n")
            report.append("3. System is ready for deployment with uncertainty quantification\n\n")
        elif all_correlated:
            report.append("### [CAUTION] UNCERTAINTY CORRELATES WITH ERROR BUT CALIBRATION IMPERFECT\n\n")
            report.append("Uncertainty estimates show good correlation with errors but calibration could improve.\n\n")
            report.append("**Recommendations:**\n")
            report.append("1. Monitor confidence interval coverage in deployment\n")
            report.append("2. Consider recalibration with larger validation set\n")
            report.append("3. Use uncertainty for relative comparison rather than absolute bounds\n\n")
        else:
            report.append("### [WARNING] UNCERTAINTY ESTIMATES NEED INVESTIGATION\n\n")
            report.append("Some properties show weak correlation between uncertainty and error.\n\n")
            report.append("**Recommendations:**\n")
            report.append("1. Investigate which samples have high uncertainty but low error\n")
            report.append("2. Consider alternative uncertainty quantification methods\n")
            report.append("3. Validate on external independent dataset before deployment\n\n")
        
        # Generated Figures
        report.append("---\n\n")
        report.append("## GENERATED VISUALIZATIONS\n\n")
        report.append("Five publication-quality figures have been generated:\n\n")
        report.append("1. **Uncertainty vs Error**: Scatter plots showing correlation between predicted uncertainty and actual error\n")
        report.append("2. **Calibration Curves**: Rolling average analysis comparing predicted vs observed error\n")
        report.append("3. **Confidence Histograms**: Distribution of confidence scores across test set\n")
        report.append("4. **Uncertainty Distributions**: How uncertainty varies across prediction range\n")
        report.append("5. **Coverage Analysis**: Actual vs predicted values with 95% confidence intervals\n\n")
        
        report.append("All figures saved in `results/uncertainty/` at 300 DPI for publication.\n\n")
        
        report.append("---\n\n")
        report.append("**Analysis Complete** | May 11, 2026\n")
        
        # Write report
        with open('uncertainty_analysis.md', 'w', encoding='utf-8') as f:
            f.writelines(report)
        
        print("    [OK] Report generated: uncertainty_analysis.md")
    
    def _print_summary(self):
        """Print final summary."""
        print("\nGENERATED DELIVERABLES:")
        print("  Report: uncertainty_analysis.md")
        print("  Figures (5):")
        for fig in sorted(self.results_dir.glob('*.png')):
            size = fig.stat().st_size / 1024
            print(f"    - {fig.name} ({size:.0f} KB)")


if __name__ == '__main__':
    analyzer = UncertaintyAnalyzer()
    analyzer.run_full_analysis()
