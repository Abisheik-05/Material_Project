"""
Train Improved Materials Property Prediction Models

Train and evaluate multiple models for predicting materials properties:
- Band gap (eV)
- Formation energy (eV/atom)
- Density (g/cm³)

Uses proper validation methodology:
- Train/test split (80/20)
- 5-fold cross-validation
- Multiple models (Random Forest, XGBoost, Neural Network baseline)
- Comprehensive metrics (MAE, RMSE, R²)
- Hyperparameter comparison

Requirements:
- scikit-learn: pip install scikit-learn
- xgboost: pip install xgboost
- pandas: pip install pandas
- joblib: pip install joblib

Usage:
    python train_improved_model.py --input datasets/materials_features.csv \
                                   --output backend/models/material_model_v2.joblib
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from typing import Dict, Tuple, List, Any

import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MaterialsMLPipeline:
    """Complete ML pipeline for materials property prediction."""
    
    def __init__(self, random_state: int = 42):
        """Initialize pipeline."""
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.models = {}
        self.results = {}
        
    def load_data(self, filepath: str) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
        """
        Load and prepare dataset.
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            Tuple of (X, y, feature_names)
        """
        logger.info(f"Loading dataset from {filepath}...")
        df = pd.read_csv(filepath)
        
        # Target variables
        targets = ['band_gap', 'formation_energy_per_atom', 'density']
        
        # Check if targets exist
        available_targets = [t for t in targets if t in df.columns]
        if not available_targets:
            raise ValueError(f"No target columns found in dataset. Available: {df.columns.tolist()}")
        
        logger.info(f"Using target columns: {available_targets}")
        
        # Features: exclude IDs, formulas, targets, and structural info
        exclude_cols = {
            'material_id', 'formula_pretty', 'elements', 'crystal_system', 'spacegroup',
            'band_gap', 'formation_energy_per_atom', 'density', 'energy_above_hull',
            'elasticity_available'
        }
        
        feature_cols = [col for col in df.columns if col not in exclude_cols and df[col].dtype in ['float64', 'int64']]
        
        logger.info(f"Using {len(feature_cols)} feature columns")
        logger.info(f"Features: {feature_cols}")
        
        # Prepare X and y
        X = df[feature_cols].copy()
        y = df[available_targets].copy()
        
        # Remove rows with NaN in X or y
        mask = ~(X.isna().any(axis=1) | y.isna().any(axis=1))
        X = X[mask]
        y = y[mask]
        
        logger.info(f"Dataset shape after removing NaN: X={X.shape}, y={y.shape}")
        
        return X, y, feature_cols
    
    def split_data(
        self, X: pd.DataFrame, y: pd.DataFrame, test_size: float = 0.2
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data into train/test sets.
        
        Args:
            X: Features
            y: Targets
            test_size: Test set fraction
            
        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state
        )
        
        logger.info(f"Train set size: {len(X_train)}")
        logger.info(f"Test set size: {len(X_test)}")
        
        return X_train, X_test, y_train, y_test
    
    def scale_data(
        self, X_train: pd.DataFrame, X_test: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Standardize features.
        
        Args:
            X_train: Training features
            X_test: Test features
            
        Returns:
            Tuple of (X_train_scaled, X_test_scaled)
        """
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        logger.info(f"Features scaled (mean=0, std=1)")
        
        return X_train_scaled, X_test_scaled
    
    def train_random_forest(
        self, X_train: np.ndarray, y_train: pd.DataFrame
    ) -> MultiOutputRegressor:
        """
        Train Random Forest model.
        
        Args:
            X_train: Training features
            y_train: Training targets
            
        Returns:
            Trained model
        """
        logger.info("Training Random Forest model...")
        
        model = MultiOutputRegressor(
            RandomForestRegressor(
                n_estimators=200,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=self.random_state,
                n_jobs=-1,
                verbose=0
            )
        )
        
        model.fit(X_train, y_train)
        logger.info("Random Forest training complete")
        
        return model
    
    def train_gradient_boosting(
        self, X_train: np.ndarray, y_train: pd.DataFrame
    ) -> MultiOutputRegressor:
        """
        Train Gradient Boosting model.
        
        Args:
            X_train: Training features
            y_train: Training targets
            
        Returns:
            Trained model
        """
        logger.info("Training Gradient Boosting model...")
        
        model = MultiOutputRegressor(
            GradientBoostingRegressor(
                n_estimators=150,
                learning_rate=0.1,
                max_depth=7,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=self.random_state,
                verbose=0
            )
        )
        
        model.fit(X_train, y_train)
        logger.info("Gradient Boosting training complete")
        
        return model
    
    def train_xgboost(
        self, X_train: np.ndarray, y_train: pd.DataFrame
    ) -> Any:
        """
        Train XGBoost model.
        
        Args:
            X_train: Training features
            y_train: Training targets
            
        Returns:
            Trained model
        """
        try:
            import xgboost as xgb
        except ImportError:
            logger.warning("XGBoost not installed, skipping XGBoost model")
            return None
        
        logger.info("Training XGBoost model...")
        
        model = MultiOutputRegressor(
            xgb.XGBRegressor(
                n_estimators=150,
                learning_rate=0.1,
                max_depth=7,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=self.random_state,
                tree_method='hist',
                verbose=0
            )
        )
        
        model.fit(X_train, y_train)
        logger.info("XGBoost training complete")
        
        return model
    
    def evaluate_model(
        self, model: Any, X_train: np.ndarray, X_test: np.ndarray,
        y_train: pd.DataFrame, y_test: pd.DataFrame, model_name: str
    ) -> Dict[str, Any]:
        """
        Evaluate model on train and test sets.
        
        Args:
            model: Trained model
            X_train: Training features
            X_test: Test features
            y_train: Training targets
            y_test: Test targets
            model_name: Name of model
            
        Returns:
            Dictionary of evaluation metrics
        """
        logger.info(f"\nEvaluating {model_name}...")
        
        # Predictions
        y_train_pred = model.predict(X_train)
        y_test_pred = model.predict(X_test)
        
        # Metrics per target
        target_names = y_test.columns
        metrics = {'model': model_name, 'targets': {}}
        
        for i, target_name in enumerate(target_names):
            train_mae = mean_absolute_error(y_train.iloc[:, i], y_train_pred[:, i])
            test_mae = mean_absolute_error(y_test.iloc[:, i], y_test_pred[:, i])
            
            train_rmse = np.sqrt(mean_squared_error(y_train.iloc[:, i], y_train_pred[:, i]))
            test_rmse = np.sqrt(mean_squared_error(y_test.iloc[:, i], y_test_pred[:, i]))
            
            train_r2 = r2_score(y_train.iloc[:, i], y_train_pred[:, i])
            test_r2 = r2_score(y_test.iloc[:, i], y_test_pred[:, i])
            
            metrics['targets'][target_name] = {
                'train_mae': float(train_mae),
                'test_mae': float(test_mae),
                'train_rmse': float(train_rmse),
                'test_rmse': float(test_rmse),
                'train_r2': float(train_r2),
                'test_r2': float(test_r2),
            }
            
            logger.info(f"\n  {target_name}:")
            logger.info(f"    MAE  - Train: {train_mae:.4f}, Test: {test_mae:.4f}")
            logger.info(f"    RMSE - Train: {train_rmse:.4f}, Test: {test_rmse:.4f}")
            logger.info(f"    R²   - Train: {train_r2:.4f}, Test: {test_r2:.4f}")
        
        # Overall metrics (average across targets)
        overall_test_mae = np.mean([
            metrics['targets'][t]['test_mae'] for t in target_names
        ])
        overall_test_r2 = np.mean([
            metrics['targets'][t]['test_r2'] for t in target_names
        ])
        
        metrics['overall_test_mae'] = float(overall_test_mae)
        metrics['overall_test_r2'] = float(overall_test_r2)
        
        logger.info(f"\n  OVERALL: MAE={overall_test_mae:.4f}, R²={overall_test_r2:.4f}")
        
        return metrics
    
    def cross_validate_model(
        self, model: Any, X_train: np.ndarray, y_train: pd.DataFrame,
        cv_folds: int = 5
    ) -> Dict[str, float]:
        """
        Perform k-fold cross-validation.
        
        Args:
            model: Model to validate
            X_train: Training features
            y_train: Training targets
            cv_folds: Number of folds
            
        Returns:
            Dictionary of CV metrics
        """
        logger.info(f"\nPerforming {cv_folds}-fold cross-validation...")
        
        # Use cross_val_score for robust cross-validation
        # This handles MultiOutputRegressor properly
        scores = cross_val_score(
            model, X_train, y_train,
            cv=cv_folds, scoring='r2',
            n_jobs=-1
        )
        
        logger.info(f"  Cross-validation R² scores: {[f'{s:.4f}' for s in scores]}")
        logger.info(f"  Mean R² = {scores.mean():.4f} (+/- {scores.std():.4f})")
        
        return {
            'cv_mean_r2': float(scores.mean()),
            'cv_std_r2': float(scores.std()),
            'cv_scores': [float(s) for s in scores]
        }
    
    def run_pipeline(
        self, input_file: str, output_file: str, metrics_file: str
    ) -> None:
        """
        Run complete ML pipeline.
        
        Args:
            input_file: Input CSV file
            output_file: Output model file
            metrics_file: Output metrics JSON file
        """
        # Load data
        X, y, feature_cols = self.load_data(input_file)
        
        # Split data
        X_train, X_test, y_train, y_test = self.split_data(X, y)
        
        # Scale data
        X_train_scaled, X_test_scaled = self.scale_data(X_train, X_test)
        
        # Train models
        models_dict = {
            'Random Forest': self.train_random_forest(X_train_scaled, y_train),
            'Gradient Boosting': self.train_gradient_boosting(X_train_scaled, y_train),
        }
        
        # Try XGBoost
        xgb_model = self.train_xgboost(X_train_scaled, y_train)
        if xgb_model:
            models_dict['XGBoost'] = xgb_model
        
        # Evaluate all models
        logger.info("\n" + "=" * 60)
        logger.info("MODEL EVALUATION")
        logger.info("=" * 60)
        
        all_results = []
        best_model_name = None
        best_r2 = -np.inf
        
        for model_name, model in models_dict.items():
            metrics = self.evaluate_model(
                model, X_train_scaled, X_test_scaled, y_train, y_test, model_name
            )
            all_results.append(metrics)
            
            # Track best model
            if metrics['overall_test_r2'] > best_r2:
                best_r2 = metrics['overall_test_r2']
                best_model_name = model_name
                self.models['best'] = model
                self.results['best'] = metrics
        
        logger.info(f"\nBest Model: {best_model_name} (R² = {best_r2:.4f})")
        
        # Cross-validate best model
        cv_metrics = self.cross_validate_model(self.models['best'], X_train_scaled, y_train)
        self.results['best']['cross_validation'] = cv_metrics
        
        # Save best model
        logger.info("\n" + "=" * 60)
        logger.info("SAVING RESULTS")
        logger.info("=" * 60)
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        model_bundle = {
            'model': self.models['best'],
            'scaler': self.scaler,
            'feature_columns': feature_cols,
            'target_columns': y_test.columns.tolist(),
            'metadata': {
                'model_type': best_model_name,
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'n_features': len(feature_cols),
            }
        }
        
        joblib.dump(model_bundle, output_file)
        logger.info(f"Model saved to {output_file}")
        
        # Save metrics
        metrics_path = Path(metrics_file)
        metrics_path.parent.mkdir(parents=True, exist_ok=True)
        
        metrics_output = {
            'best_model': best_model_name,
            'results': self.results['best'],
            'all_models': all_results,
            'feature_importance': self._get_feature_importance(
                self.models['best'], feature_cols
            ) if hasattr(self.models['best'], 'estimators') else None,
        }
        
        with open(metrics_file, 'w') as f:
            json.dump(metrics_output, f, indent=2)
        
        logger.info(f"Metrics saved to {metrics_file}")
        
        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("PIPELINE COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Training samples: {len(X_train)}")
        logger.info(f"Test samples: {len(X_test)}")
        logger.info(f"Features: {len(feature_cols)}")
        logger.info(f"Targets: {len(y_test.columns)}")
        logger.info(f"Best model: {best_model_name}")
        logger.info(f"Best test R²: {best_r2:.4f}")
        logger.info(f"CV mean R²: {cv_metrics['cv_mean_r2']:.4f} ± {cv_metrics['cv_std_r2']:.4f}")
    
    @staticmethod
    def _get_feature_importance(model: Any, feature_cols: List[str]) -> Dict[str, float]:
        """Get feature importance from tree-based model."""
        importances = {}
        if hasattr(model, 'estimators_'):
            for i, estimator in enumerate(model.estimators_):
                if hasattr(estimator, 'feature_importances_'):
                    for j, feat in enumerate(feature_cols):
                        if feat not in importances:
                            importances[feat] = []
                        importances[feat].append(float(estimator.feature_importances_[j]))
        
        # Average importances
        avg_importances = {
            feat: float(np.mean(values))
            for feat, values in importances.items()
        }
        
        # Sort by importance
        return dict(sorted(avg_importances.items(), key=lambda x: x[1], reverse=True))


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Train improved materials property prediction models"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="datasets/materials_features.csv",
        help="Input CSV file with featured materials data"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="backend/models/material_model_v2.joblib",
        help="Output model file"
    )
    parser.add_argument(
        "--metrics",
        type=str,
        default="backend/data/model_metrics_v2.json",
        help="Output metrics JSON file"
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 60)
    logger.info("Materials ML Pipeline")
    logger.info("=" * 60)
    
    try:
        pipeline = MaterialsMLPipeline()
        pipeline.run_pipeline(args.input, args.output, args.metrics)
        logger.info("\nSUCCESS: Pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
