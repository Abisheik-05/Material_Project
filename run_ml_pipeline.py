"""
Quick-start script to run the complete ML pipeline in sequence.

Usage:
    python run_ml_pipeline.py --api-key YOUR_MP_API_KEY
    
    Or with MP_API_KEY in environment:
    python run_ml_pipeline.py
"""

import sys
import os
import subprocess
import logging
from pathlib import Path
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_command(cmd: list, description: str) -> bool:
    """Run a command and return success/failure."""
    logger.info(f"\n{'='*60}")
    logger.info(f"Step: {description}")
    logger.info(f"{'='*60}")
    
    try:
        result = subprocess.run(cmd, check=True)
        logger.info(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} - FAILED (exit code: {e.returncode})")
        return False
    except Exception as e:
        logger.error(f"❌ {description} - ERROR: {e}")
        return False


def main():
    """Run complete ML pipeline."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run complete MaterialAI ML pipeline")
    parser.add_argument("--api-key", type=str, default=None, help="Materials Project API key")
    parser.add_argument("--num-materials", type=int, default=5000, help="Number of materials to fetch")
    parser.add_argument("--skip-fetch", action="store_true", help="Skip data fetching step")
    parser.add_argument("--skip-features", action="store_true", help="Skip feature engineering step")
    
    args = parser.parse_args()
    
    # Load environment
    load_dotenv()
    
    logger.info("MaterialAI ML Pipeline - Complete Rebuild")
    logger.info("=" * 60)
    
    # Check API key
    api_key = args.api_key or os.getenv("MP_API_KEY")
    if not api_key and not args.skip_fetch:
        logger.error("ERROR: MP_API_KEY not found!")
        logger.error("Please provide via --api-key or set MP_API_KEY environment variable")
        sys.exit(1)
    
    steps_completed = 0
    steps_failed = 0
    
    # Step 1: Fetch materials
    if not args.skip_fetch:
        fetch_cmd = [
            sys.executable, "fetch_materials_dataset.py",
            "--num-materials", str(args.num_materials),
        ]
        if api_key:
            fetch_cmd.extend(["--api-key", api_key])
        
        if run_command(fetch_cmd, "Fetch Materials Dataset"):
            steps_completed += 1
        else:
            steps_failed += 1
            logger.error("Stopping pipeline due to fetch failure")
            sys.exit(1)
    else:
        logger.info("Skipping data fetching step")
    
    # Step 2: Feature engineering
    if not args.skip_features:
        feature_cmd = [sys.executable, "feature_engineering.py"]
        if run_command(feature_cmd, "Compute Features"):
            steps_completed += 1
        else:
            steps_failed += 1
            logger.error("Stopping pipeline due to feature engineering failure")
            sys.exit(1)
    else:
        logger.info("Skipping feature engineering step")
    
    # Step 3: Train models
    train_cmd = [sys.executable, "train_improved_model.py"]
    if run_command(train_cmd, "Train Models"):
        steps_completed += 1
    else:
        steps_failed += 1
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("PIPELINE SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Steps completed: {steps_completed}")
    logger.info(f"Steps failed: {steps_failed}")
    
    if steps_failed == 0:
        logger.info("\n✅ ALL STEPS COMPLETED SUCCESSFULLY!")
        logger.info("\nOutput files generated:")
        logger.info("  • datasets/materials_large.csv (dataset)")
        logger.info("  • datasets/materials_features.csv (with features)")
        logger.info("  • backend/models/material_model_v2.joblib (trained model)")
        logger.info("  • backend/data/model_metrics_v2.json (metrics)")
        logger.info("\nNext step: Update backend to use new model_v2")
        return 0
    else:
        logger.error(f"\n❌ PIPELINE FAILED ({steps_failed} step(s) failed)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
