# MaterialAI ML Pipeline - Script Documentation

## Overview

This directory contains scripts for rebuilding the ML foundation of MaterialAI using real materials data from the Materials Project database.

## Scripts

### 1. `fetch_materials_dataset.py`
**Download materials from Materials Project API**

Downloads and cleans real materials data for training.

```bash
python fetch_materials_dataset.py \
    --api-key YOUR_MP_API_KEY \
    --num-materials 5000 \
    --output datasets/materials_large.csv \
    --checkpoint mp_checkpoint.json
```

**Arguments:**
- `--api-key`: Materials Project API key (or set MP_API_KEY env var)
- `--num-materials`: Target number of materials (default: 5000)
- `--output`: Output CSV file (default: datasets/materials_large.csv)
- `--checkpoint`: Checkpoint file for resuming (default: mp_checkpoint.json)

**Features:**
- Batch downloads with rate limiting
- Automatic retry on failures (3 attempts with exponential backoff)
- Checkpoint saving every 500 materials (can resume if interrupted)
- Removes duplicates and outliers
- Produces cleaned CSV with 12 columns

**Output: `datasets/materials_large.csv`**
```
material_id,formula_pretty,band_gap,formation_energy_per_atom,density,...
mp-123,Fe2O3,2.1,0.85,5.24,...
...
```

---

### 2. `feature_engineering.py`
**Extract advanced features from chemical compositions**

Computes periodic table-based features for each material.

```bash
python feature_engineering.py \
    --input datasets/materials_large.csv \
    --output datasets/materials_features.csv
```

**Arguments:**
- `--input`: Input CSV from fetch script (default: datasets/materials_large.csv)
- `--output`: Output CSV with features (default: datasets/materials_features.csv)

**Features computed (14 new columns):**
- `mean_EN`: Mean electronegativity (Pauling scale)
- `std_EN`: Std dev of electronegativity
- `mean_radius`: Mean atomic radius (Å)
- `std_radius`: Std dev of atomic radius
- `mean_mass`: Mean atomic mass (amu)
- `std_mass`: Std dev of atomic mass
- `mean_IE`: Mean ionization energy (eV)
- `std_IE`: Std dev of ionization energy
- `mean_valence`: Mean valence electrons
- `total_d_electrons`: Sum of d-electrons (metallicity indicator)
- `total_f_electrons`: Sum of f-electrons (rare earth indicator)
- `n_elements`: Number of unique elements
- `transition_metals`: Count of transition metals
- `rare_earths`: Count of rare earth elements

**Example:**
```
Fe2O3:
  mean_EN = 2.99 (range: Fe:1.83 to O:3.44)
  total_d_electrons = 12 (Fe: 6 × 2 atoms)
  transition_metals = 1 (Fe is transition metal)
  n_elements = 2
```

**Output: `datasets/materials_features.csv`**
- Input columns: 12 (material properties)
- New columns: 14 (engineered features)
- Total columns: 38 (including original data)

---

### 3. `train_improved_model.py`
**Train and evaluate multiple ML models**

Trains Random Forest, Gradient Boosting, and XGBoost with proper validation.

```bash
python train_improved_model.py \
    --input datasets/materials_features.csv \
    --output backend/models/material_model_v2.joblib \
    --metrics backend/data/model_metrics_v2.json
```

**Arguments:**
- `--input`: Input CSV with features (default: datasets/materials_features.csv)
- `--output`: Output model file (default: backend/models/material_model_v2.joblib)
- `--metrics`: Output metrics JSON (default: backend/data/model_metrics_v2.json)

**Training methodology:**

1. **Data preparation**
   - Load featured dataset
   - Remove rows with missing targets
   - Train/test split: 80/20 (4 samples per 5)

2. **Feature scaling**
   - StandardScaler: mean=0, std=1
   - Prevents large-scale features from dominating

3. **Models trained (each with 3 output heads)**
   - **Random Forest**: 200 trees, max_depth=20
   - **Gradient Boosting**: 150 trees, max_depth=7, learning_rate=0.1
   - **XGBoost**: 150 trees, max_depth=7, subsample=0.8

4. **Evaluation per model**
   - MAE (Mean Absolute Error)
   - RMSE (Root Mean Squared Error)
   - R² score (coefficient of determination)
   - Separate metrics for each target property

5. **Best model selection**
   - Highest overall test R² wins
   - Typically: Gradient Boosting > XGBoost > Random Forest

6. **Cross-validation**
   - 5-fold CV on training set
   - Reported as: mean_R² ± std_R²

**Output files:**

1. **`backend/models/material_model_v2.joblib`** (50-100 MB)
   ```python
   {
       'model': <trained MultiOutputRegressor>,
       'scaler': <StandardScaler>,
       'feature_columns': [...],  # 38 feature names
       'target_columns': ['band_gap', 'formation_energy_per_atom', 'density'],
       'metadata': {
           'model_type': 'Gradient Boosting',
           'training_samples': 3900,
           'test_samples': 976,
           'n_features': 38,
       }
   }
   ```

2. **`backend/data/model_metrics_v2.json`**
   ```json
   {
       "best_model": "Gradient Boosting",
       "results": {
           "targets": {
               "band_gap": {
                   "train_mae": 0.1234,
                   "test_mae": 0.4567,
                   "train_rmse": 0.2345,
                   "test_rmse": 0.6789,
                   "train_r2": 0.9123,
                   "test_r2": 0.7234
               },
               ...
           },
           "overall_test_mae": 0.1875,
           "overall_test_r2": 0.6197,
           "cross_validation": {
               "cv_mean_r2": 0.6124,
               "cv_std_r2": 0.0456
           }
       }
   }
   ```

**Metrics interpretation:**
- **MAE**: Average absolute error in same units as target
  - Band gap MAE 0.45 eV = model off by ~0.45 eV on average
- **RMSE**: Root mean squared error (penalizes large errors more)
- **R²**: 0 = as bad as predicting mean, 1 = perfect
  - **R² < 0**: Worse than predicting mean (broken model)
  - **0 < R² < 0.3**: Poor model
  - **0.3 < R² < 0.6**: Moderate model
  - **0.6 < R² < 0.8**: Good model
  - **R² > 0.8**: Excellent model

---

### 4. `run_ml_pipeline.py`
**Run all three steps in sequence**

Orchestrates complete pipeline with error handling.

```bash
# Full pipeline with API key
python run_ml_pipeline.py --api-key YOUR_API_KEY --num-materials 5000

# Or with MP_API_KEY in environment
python run_ml_pipeline.py

# Skip data fetching (if already have materials_features.csv)
python run_ml_pipeline.py --skip-fetch --skip-features

# Smaller test run
python run_ml_pipeline.py --num-materials 500
```

**Arguments:**
- `--api-key`: Materials Project API key (optional if MP_API_KEY set)
- `--num-materials`: Materials to fetch (default: 5000)
- `--skip-fetch`: Skip fetching step (if data already downloaded)
- `--skip-features`: Skip feature engineering (if already computed)

**Output:**
```
========================================================
Step: Fetch Materials Dataset
========================================================
✅ Fetch Materials Dataset - SUCCESS

========================================================
Step: Compute Features
========================================================
✅ Compute Features - SUCCESS

========================================================
Step: Train Models
========================================================
✅ Train Models - SUCCESS

========================================================
PIPELINE SUMMARY
========================================================
Steps completed: 3
Steps failed: 0

✅ ALL STEPS COMPLETED SUCCESSFULLY!

Output files generated:
  • datasets/materials_large.csv (dataset)
  • datasets/materials_features.csv (with features)
  • backend/models/material_model_v2.joblib (trained model)
  • backend/data/model_metrics_v2.json (metrics)
```

---

## Installation

```bash
# Install/update dependencies
pip install -r backend/requirements.txt

# Includes: mp-api, pymatgen, scikit-learn, xgboost, pandas, numpy, etc.
```

## Quick Start

```bash
# 1. Set API key
$env:MP_API_KEY = "YOUR_API_KEY_HERE"

# 2. Run complete pipeline
python run_ml_pipeline.py --num-materials 5000

# Done! Model saved to backend/models/material_model_v2.joblib
```

## Expected Runtime

| Step | Time | Notes |
|------|------|-------|
| Fetch materials | 15-30 min | Depends on API, 100 materials/batch |
| Feature engineering | 2-5 min | Fast, mostly parsing |
| Model training | 10-20 min | Trains 3 models, CV on each |
| **Total** | **45-60 min** | First run takes longest |

## Computational Requirements

- **RAM**: 4-8 GB (for 5,000 materials)
- **CPU**: Modern multi-core processor helpful
- **Disk**: ~100 MB for datasets + models
- **Internet**: Required for fetching from Materials Project

## Troubleshooting

### "MP_API_KEY not found"
```bash
# Get free key from https://materialsproject.org/api
# Set it temporarily
$env:MP_API_KEY = "YOUR_KEY"

# Or create backend/.env
MP_API_KEY=YOUR_KEY
```

### "XGBoost not installed"
```bash
pip install xgboost
# Pipeline will continue without it if installation fails
```

### "Fetch timeout / Connection error"
- Materials Project API sometimes rate limits or has brief downtime
- Script automatically retries 3 times with exponential backoff
- Can resume from checkpoint if interrupted

### "Out of memory during training"
- Reduce `--num-materials` to 1000-2000
- Or add more RAM

### "Feature engineering is slow"
- Normal for 5,000+ materials (uses periodic table lookups)
- Takes 2-5 minutes, not a problem

---

## Advanced Usage

### Resume interrupted fetch
```bash
python fetch_materials_dataset.py --checkpoint mp_checkpoint.json
# Automatically resumes from last saved checkpoint
```

### Train on existing data without fetching
```bash
python run_ml_pipeline.py --skip-fetch --skip-features
# Only trains models on materials_features.csv
```

### Evaluate different dataset size
```bash
# Compare models with 1000 vs 5000 materials
python run_ml_pipeline.py --num-materials 1000
# Then rename outputs and repeat with 5000
```

### Fine-tune model hyperparameters
Edit `train_improved_model.py`:
```python
# RandomForestRegressor parameters
RandomForestRegressor(
    n_estimators=200,      # More trees = slower but often better
    max_depth=20,          # Deeper = better fit but overfitting risk
    min_samples_split=5,   # Minimum samples to split node
    min_samples_leaf=2,    # Minimum samples per leaf
)
```

---

## Integration with Backend

Once models are trained:

### 1. Update `backend/services/property_predictor.py`
```python
# Line ~8, change:
MODEL_PATH = BASE_DIR / "models" / "material_model.joblib"

# To:
MODEL_PATH = BASE_DIR / "models" / "material_model_v2.joblib"
```

### 2. Restart backend
```bash
cd backend
uvicorn main:app --reload
```

### 3. Test prediction accuracy
```bash
# Frontend Dashboard → Enter parameters
# Should now get better predictions!
```

---

## Metrics Reference

### Dataset Statistics (after processing)
```
Fetched: 5,000 materials
Kept: ~4,500 materials (90% retention)
Elements covered: ~50-80 unique elements
Crystal systems: 7 types
```

### Feature Statistics
```
Total features: 38
  - Material properties: 12 (from MP)
  - Engineered features: 14 (composition-based)
  - Original properties: 12 (duplicate coverage)

Example distribution:
  Mean electronegativity: 1.5 - 3.0
  Transition metals: 0 - 6 per formula
  Total d-electrons: 0 - 60
```

### Model Performance Targets
```
Band gap prediction:
  R² > 0.65 (good)
  MAE < 0.5 eV (acceptable)

Formation energy:
  R² > 0.60 (good)
  MAE < 0.05 eV/atom

Density:
  R² > 0.55 (moderate)
  MAE < 0.5 g/cm³
```

---

## For Research / Publication

To extend this pipeline for paper submission:

1. **Add uncertainty quantification**
   ```python
   # Implement prediction intervals
   # Use ensemble std dev from bootstrap samples
   ```

2. **Structure-based features**
   ```python
   # Use crystal system, spacegroup symmetry
   # Compute packing fractions
   ```

3. **Validation on DFT data**
   ```python
   # Compare predictions vs computed properties
   # Document predictions vs experimental agreement
   ```

4. **Ablation studies**
   ```python
   # Remove feature categories one at a time
   # Measure performance drop
   ```

5. **Comparison to baselines**
   ```python
   # Compare vs simple linear regression
   # Compare vs other published models
   ```

---

## References

- **Materials Project**: https://materialsproject.org/
- **mp-api client**: https://github.com/materialsproject/api
- **pymatgen**: https://pymatgen.org/
- **scikit-learn**: https://scikit-learn.org/
- **XGBoost**: https://xgboost.readthedocs.io/

---

## License

This pipeline is part of MaterialAI project.
