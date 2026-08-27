#!/usr/bin/env python3
"""
Quick test ML pipeline using synthetic data.

This skips the slow API fetch and uses synthetic materials data to demonstrate
the complete feature engineering and model training pipeline.
"""

import subprocess
import sys
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_command(cmd: list, description: str) -> bool:
    """Run a command and return success status."""
    logger.info(f"\n{'='*60}")
    logger.info(f"▶ {description}")
    logger.info(f"{'='*60}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        logger.info(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} - FAILED (exit code: {e.returncode})")
        return False
    except FileNotFoundError as e:
        logger.error(f"❌ {description} - Command not found: {e}")
        return False


def main():
    """Run the test pipeline."""
    logger.info("="*60)
    logger.info("MaterialAI ML Pipeline - Quick Test (Synthetic Data)")
    logger.info("="*60)
    
    # Step 1: Generate synthetic dataset
    if not run_command(
        [sys.executable, "generate_synthetic_dataset.py"],
        "Generate Synthetic Materials Dataset"
    ):
        return False
    
    # Step 2: Feature engineering
    if not run_command(
        [sys.executable, "feature_engineering.py"],
        "Feature Engineering"
    ):
        return False
    
    # Step 3: Train models
    if not run_command(
        [sys.executable, "train_improved_model.py"],
        "Train Improved ML Models"
    ):
        return False
    
    # Verify outputs
    logger.info(f"\n{'='*60}")
    logger.info("📊 Verifying Output Files")
    logger.info(f"{'='*60}")
    
    expected_files = [
        ("datasets/materials_large.csv", "Synthetic materials"),
        ("datasets/materials_features.csv", "Materials with features"),
        ("backend/models/material_model_v2.joblib", "Trained model"),
        ("backend/data/model_metrics_v2.json", "Model metrics"),
    ]
    
    all_exist = True
    for filepath, description in expected_files:
        path = Path(filepath)
        if path.exists():
            size_mb = path.stat().st_size / (1024 * 1024)
            logger.info(f"✅ {description}: {filepath} ({size_mb:.2f} MB)")
        else:
            logger.warning(f"❌ {description}: {filepath} (NOT FOUND)")
            all_exist = False
    
    if all_exist:
        logger.info(f"\n{'='*60}")
        logger.info("🎉 PIPELINE COMPLETE - All files generated successfully!")
        logger.info(f"{'='*60}")
        logger.info("\n📌 Next Steps:")
        logger.info("1. Review model_metrics_v2.json for model performance")
        logger.info("2. Update backend/services/property_predictor.py (line 8)")
        logger.info("   Change: material_model.joblib → material_model_v2.joblib")
        logger.info("3. Restart backend: cd backend && uvicorn main:app --reload")
        logger.info("4. Test predictions on frontend: http://localhost:5173\n")
        return True
    else:
        logger.info(f"\n{'='*60}")
        logger.info("⚠️  PIPELINE INCOMPLETE - Some files missing")
        logger.info(f"{'='*60}\n")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
