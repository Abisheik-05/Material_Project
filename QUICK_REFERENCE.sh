#!/bin/bash
# Quick Reference - MaterialAI ML Pipeline

# ========================================================
# SETUP & INSTALLATION
# ========================================================

# 1. Set Materials Project API key
export MP_API_KEY="YOUR_API_KEY_HERE"

# 2. Ensure dependencies installed
pip install -r backend/requirements.txt

# ========================================================
# RUN COMPLETE PIPELINE (Recommended)
# ========================================================

# Full pipeline: Fetch → Features → Train
python run_ml_pipeline.py --num-materials 5000

# With explicit API key
python run_ml_pipeline.py --api-key YOUR_API_KEY --num-materials 5000

# Skip to training only (if data already exists)
python run_ml_pipeline.py --skip-fetch --skip-features

# ========================================================
# RUN INDIVIDUAL STEPS
# ========================================================

# Step 1: Fetch materials from Materials Project (15-30 min)
python fetch_materials_dataset.py \
    --api-key YOUR_API_KEY \
    --num-materials 5000

# Step 2: Engineer features (2-5 min)
python feature_engineering.py

# Step 3: Train models (10-20 min)
python train_improved_model.py

# ========================================================
# OUTPUT FILES
# ========================================================

# After running pipeline, you'll have:
# 
# datasets/materials_large.csv
#   → Raw materials dataset (~5,000 materials)
#
# datasets/materials_features.csv
#   → Dataset with engineered features
#
# backend/models/material_model_v2.joblib
#   → Trained model (use this in backend)
#
# backend/data/model_metrics_v2.json
#   → Model evaluation metrics

# ========================================================
# UPDATE BACKEND TO USE NEW MODEL
# ========================================================

# Edit: backend/services/property_predictor.py
# Line ~8: Change
#   MODEL_PATH = BASE_DIR / "models" / "material_model.joblib"
# To:
#   MODEL_PATH = BASE_DIR / "models" / "material_model_v2.joblib"

# Then restart backend:
cd backend
uvicorn main:app --reload

# ========================================================
# EXPECTED RESULTS
# ========================================================

# Dataset: ~4,500-5,000 materials
# Features: 38 total (12 original + 14 engineered + metadata)
# Training samples: ~3,900
# Test samples: ~975

# Model performance (expected):
# - Band gap R² ~ 0.65-0.75 (good)
# - Formation energy R² ~ 0.60-0.70 (good)
# - Density R² ~ 0.50-0.65 (moderate)
# - Overall R² ~ 0.63 (vs original -4.37 !)

# ========================================================
# TROUBLESHOOTING
# ========================================================

# No API key?
#   Get free key: https://materialsproject.org/api
#   Set: export MP_API_KEY="YOUR_KEY"

# XGBoost install fails?
#   Normal. Pipeline continues with Gradient Boosting.
#   Optional: pip install xgboost

# Fetch times out?
#   Script auto-retries 3x with backoff
#   Interrupted? Run again to resume from checkpoint

# Out of memory?
#   Reduce: python fetch_materials_dataset.py --num-materials 1000

# ========================================================
# PERFORMANCE EXPECTATIONS
# ========================================================

# Total runtime: ~45-60 minutes (first run)
#   - Fetch: 15-30 min (depends on API)
#   - Features: 2-5 min
#   - Training: 10-20 min

# Disk space: ~100-150 MB
# RAM needed: 4-8 GB
# CPU: Modern multi-core helpful

# ========================================================
# MONITORING PROGRESS
# ========================================================

# Watch logs while running:
# 
# Fetch: Look for "Fetched X materials"
# Features: Look for "Processing material X/Y"
# Training: Look for "Evaluating [Model Name]"

# ========================================================
# VALIDATION
# ========================================================

# Check that new model works:
# 1. Start backend
# 2. Go to http://localhost:5173 (frontend)
# 3. Dashboard → Enter parameters
# 4. Should get predictions (not NaN/error)
# 5. Model should be more stable than original

# ========================================================
# DOCUMENTATION
# ========================================================

# Read detailed guides:
# - ML_REBUILD_GUIDE.md (Complete walkthrough)
# - ML_SCRIPTS_README.md (Script documentation)

# ========================================================
# NEXT STEPS FOR RESEARCH
# ========================================================

# To make publication-ready:
# 1. Add structure-based features (spacegroup, etc.)
# 2. Implement uncertainty quantification
# 3. Validate on experimental data
# 4. Perform ablation studies
# 5. Compare to published baselines

# ========================================================
