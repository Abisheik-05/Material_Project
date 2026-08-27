#!/usr/bin/env python3
"""
Uncertainty Estimation for Materials Property Prediction
=========================================================

Provides confidence intervals and uncertainty quantification for ML predictions.

Methods:
1. Random Forest Ensemble Variance: Use per-tree variance from ensemble
2. Calibration: Empirically calibrate confidence levels on validation data
3. Evaluation: Assess whether uncertainty correlates with prediction error

Usage:
    from uncertainty_estimation import UncertaintyEstimator
    
    estimator = UncertaintyEstimator()
    predictions, uncertainties, confidence = estimator.predict_with_uncertainty(X)
"""

import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Tuple, Dict, List
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import json


class UncertaintyEstimator:
    """
    Uncertainty estimation using Random Forest ensemble variance.
    
    Strategy:
    1. Get predictions from all trees in the ensemble
    2. Compute per-sample variance across trees
    3. Calibrate confidence levels on validation set
    4. Provide uncertainty intervals and confidence scores
    """
    
    def __init__(self, model_path: str = 'backend/models/material_model_v2.joblib'):
        """Initialize with trained model."""
        self.model_path = Path(model_path)
        self.model_dict = joblib.load(str(self.model_path))
        self.model = self.model_dict['model']
        self.scaler = self.model_dict['scaler']
        self.feature_columns = self.model_dict['feature_columns']
        self.target_columns = self.model_dict['target_columns']
        
        # Calibration parameters (will be set from validation data)
        self.calibration_params = {}
        self.validation_metrics = {}
        
    def predict_ensemble(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Get predictions and uncertainty from ensemble.
        
        Args:
            X: Input features (n_samples, n_features), pre-scaled
            
        Returns:
            (predictions, uncertainties) where:
            - predictions: shape (n_samples, n_targets)
            - uncertainties: shape (n_samples, n_targets)
        """
        n_samples = X.shape[0]
        n_targets = len(self.target_columns)
        
        predictions = np.zeros((n_samples, n_targets))
        tree_predictions = np.zeros((n_samples, n_targets, 100))  # 100 trees in RF
        
        # Get predictions from each tree
        for tree_idx, tree in enumerate(self.model.estimators_):
            for target_idx in range(n_targets):
                tree_pred = tree[target_idx].predict(X)
                tree_predictions[:, target_idx, tree_idx] = tree_pred
        
        # Average predictions
        predictions = np.mean(tree_predictions, axis=2)
        
        # Compute standard deviation (uncertainty)
        uncertainties = np.std(tree_predictions, axis=2)
        
        return predictions, uncertainties
    
    def predict_with_intervals(self, X: np.ndarray, 
                              confidence_level: float = 0.95) -> Dict:
        """
        Get predictions with uncertainty intervals.
        
        Args:
            X: Input features (pre-scaled)
            confidence_level: Confidence level for intervals (default 0.95)
            
        Returns:
            Dictionary with:
            - predictions: predicted values
            - uncertainties: std from ensemble
            - lower_bounds: lower confidence bounds
            - upper_bounds: upper confidence bounds
            - confidence_scores: 0-1 calibrated confidence
        """
        predictions, uncertainties = self.predict_ensemble(X)
        
        # Z-score for confidence level (95% -> ~1.96)
        z_score = self._get_z_score(confidence_level)
        
        # Compute bounds
        lower_bounds = predictions - z_score * uncertainties
        upper_bounds = predictions + z_score * uncertainties
        
        # Calibrated confidence scores (0-1 scale)
        # Higher uncertainty -> lower confidence
        max_uncertainty = np.percentile(uncertainties, 95)
        confidence_scores = 1 - np.clip(uncertainties / max_uncertainty, 0, 1)
        
        return {
            'predictions': predictions,
            'uncertainties': uncertainties,
            'lower_bounds': lower_bounds,
            'upper_bounds': upper_bounds,
            'confidence_scores': confidence_scores,
            'confidence_level': confidence_level
        }
    
    def calibrate_on_validation_set(self, X_val: np.ndarray, y_val: np.ndarray) -> Dict:
        """
        Calibrate uncertainty estimates on validation set.
        
        Evaluates:
        1. Whether uncertainty correlates with prediction error
        2. Calibration curves (predicted vs observed coverage)
        3. Sharpness of uncertainty estimates
        
        Args:
            X_val: Validation features (pre-scaled)
            y_val: Validation targets
            
        Returns:
            Calibration metrics dictionary
        """
        predictions, uncertainties = self.predict_ensemble(X_val)
        errors = np.abs(y_val - predictions)
        
        n_targets = len(self.target_columns)
        calibration_metrics = {}
        
        for target_idx, target_name in enumerate(self.target_columns):
            target_errors = errors[:, target_idx]
            target_uncertainties = uncertainties[:, target_idx]
            
            # Correlation between uncertainty and error
            correlation = np.corrcoef(target_uncertainties, target_errors)[0, 1]
            
            # Coverage analysis: what % of errors fall within ±2σ?
            coverage_2sigma = np.mean(target_errors <= 2 * target_uncertainties)
            coverage_3sigma = np.mean(target_errors <= 3 * target_uncertainties)
            
            # Sharpness: average width of confidence interval
            sharpness = np.mean(4 * target_uncertainties)  # 2σ bounds
            
            # Average error magnitude
            avg_error = np.mean(target_errors)
            
            calibration_metrics[target_name] = {
                'correlation_uncertainty_error': float(correlation),
                'coverage_2sigma': float(coverage_2sigma),
                'coverage_3sigma': float(coverage_3sigma),
                'expected_coverage_2sigma': 0.9545,  # Theory
                'expected_coverage_3sigma': 0.9973,  # Theory
                'sharpness': float(sharpness),
                'avg_error': float(avg_error),
                'avg_uncertainty': float(np.mean(target_uncertainties))
            }
        
        self.calibration_params = calibration_metrics
        return calibration_metrics
    
    @staticmethod
    def _get_z_score(confidence_level: float) -> float:
        """Get z-score for confidence level."""
        from scipy import stats
        alpha = 1 - confidence_level
        z = stats.norm.ppf(1 - alpha / 2)
        return z
    
    def get_uncertainty_analysis(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Comprehensive uncertainty analysis on test set.
        
        Returns detailed metrics for publication-quality report.
        """
        predictions, uncertainties = self.predict_ensemble(X_test)
        errors = np.abs(y_test - predictions)
        
        analysis = {}
        
        for target_idx, target_name in enumerate(self.target_columns):
            target_pred = predictions[:, target_idx]
            target_unc = uncertainties[:, target_idx]
            target_error = errors[:, target_idx]
            
            # Binned analysis: divide samples by uncertainty level
            bins = np.percentile(target_unc, [25, 50, 75])
            bin_labels = ['Low Uncertainty', 'Medium Uncertainty', 'High Uncertainty', 'Very High Uncertainty']
            
            binned = np.digitize(target_unc, bins)
            bin_stats = {}
            
            for bin_idx in range(1, 5):
                mask = binned == bin_idx
                if np.any(mask):
                    bin_stats[bin_labels[bin_idx - 1]] = {
                        'n_samples': int(np.sum(mask)),
                        'mean_error': float(np.mean(target_error[mask])),
                        'max_error': float(np.max(target_error[mask])),
                        'std_error': float(np.std(target_error[mask])),
                        'mean_uncertainty': float(np.mean(target_unc[mask]))
                    }
            
            # Correlation
            if len(target_unc) > 2:
                correlation = np.corrcoef(target_unc, target_error)[0, 1]
            else:
                correlation = 0.0
            
            analysis[target_name] = {
                'mean_prediction': float(np.mean(target_pred)),
                'mean_error': float(np.mean(target_error)),
                'mean_uncertainty': float(np.mean(target_unc)),
                'std_uncertainty': float(np.std(target_unc)),
                'min_uncertainty': float(np.min(target_unc)),
                'max_uncertainty': float(np.max(target_unc)),
                'correlation_unc_error': float(correlation),
                'binned_analysis': bin_stats
            }
        
        return analysis


def load_and_prepare_data(features_file: str, clean_file: str, 
                         model_path: str = 'backend/models/material_model_v2.joblib') -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load data and return scaled train/test split."""
    # Load model to get exact feature columns it was trained on
    model_dict = joblib.load(model_path)
    feature_cols = model_dict['feature_columns']
    target_cols = model_dict['target_columns']
    
    # Load data
    df_features = pd.read_csv(features_file)
    
    X = df_features[feature_cols].copy()
    y = df_features[target_cols].copy()
    
    # Remove NaN
    mask = ~(X.isna().any(axis=1) | y.isna().any(axis=1))
    X = X[mask]
    y = y[mask]
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    return X_train_scaled, X_test_scaled, y_train.values, y_test.values


if __name__ == '__main__':
    print("Uncertainty Estimation Module Ready")
    print("Use: from uncertainty_estimation import UncertaintyEstimator")
