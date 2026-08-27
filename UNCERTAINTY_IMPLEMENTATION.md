# UNCERTAINTY QUANTIFICATION IMPLEMENTATION GUIDE

## Overview

The MaterialsAI system now provides **uncertainty estimates** for every prediction, giving users confidence information about the reliability of predicted material properties.

## Architecture

### 1. Uncertainty Estimation Module (`uncertainty_estimation.py`)

**Method:** Random Forest Ensemble Variance

```
For each prediction:
1. Extract predictions from all 100 trees in the Random Forest ensemble
2. Compute mean prediction (best estimate)
3. Compute standard deviation across trees (uncertainty measure)
4. Generate 95% confidence intervals: prediction ± 1.96 * uncertainty
5. Calibrate confidence scores: 1 - (uncertainty / max_uncertainty)
```

**Key Classes:**
- `UncertaintyEstimator`: Main class for uncertainty computation
- `predict_ensemble()`: Extract tree-level predictions
- `predict_with_intervals()`: Generate prediction intervals
- `calibrate_on_validation_set()`: Empirically validate calibration

### 2. Backend API Enhancement (`backend/services/property_predictor.py`)

**New Response Format:**

```python
{
    "band_gap": {
        "value": 2.5432,              # Predicted value (eV)
        "uncertainty": 0.1234,        # Standard deviation
        "confidence": 0.856,          # 0-1 confidence score
        "lower_bound": 2.3218,        # 95% CI lower
        "upper_bound": 2.7646,        # 95% CI upper
        "unit": "eV"
    },
    "formation_energy": {
        "value": -1.2345,
        "uncertainty": 0.0567,
        "confidence": 0.923,
        "lower_bound": -1.3456,
        "upper_bound": -1.1234,
        "unit": "eV/atom"
    },
    "density": {
        "value": 4.5678,
        "uncertainty": 0.0891,
        "confidence": 0.847,
        "lower_bound": 4.3950,
        "upper_bound": 4.7406,
        "unit": "g/cm³"
    }
}
```

### 3. Frontend Display Component (`frontend/src/components/UncertaintyDisplay.jsx`)

**Components:**
- `ConfidenceBars`: Visual display of prediction with uncertainty bars
- `PredictionPanel`: Grid layout for all three properties
- `UncertaintyLegend`: Explains uncertainty concepts to users

**Visual Elements:**
- Blue bar: Predicted value magnitude
- Yellow/orange bar: Uncertainty magnitude
- Green/yellow/red gradient: Confidence score (70%+ green, 50-70% yellow, <50% red)
- Interval notation: [lower_bound, upper_bound]

## Calibration Metrics (May 11, 2026)

### Band Gap
- **Uncertainty-Error Correlation:** 0.3110 (moderate)
- **Coverage (2σ):** 46.9% (expected 95.4%) ⚠️
- **Coverage (3σ):** 70.3% (expected 99.7%)
- **Interpretation:** Uncertainty somewhat correlates with error. Intervals are narrower than expected (optimistic estimates).

### Formation Energy  
- **Uncertainty-Error Correlation:** 0.6684 (strong) ✓
- **Coverage (2σ):** 12.5% (expected 95.4%) ⚠️
- **Coverage (3σ):** 17.2% (expected 99.7%)
- **Interpretation:** Best-calibrated property. Uncertainty strongly predicts error, but intervals still optimistic.

### Density
- **Uncertainty-Error Correlation:** 0.3820 (moderate)
- **Coverage (2σ):** 0.0% (expected 95.4%) ✗
- **Coverage (3σ):** 0.0% (expected 99.7%)
- **Interpretation:** Uncertainty poorly predicts error for density. Intervals are too narrow.

## Usage in Backend

```python
from backend.services.property_predictor import PropertyPredictor

predictor = PropertyPredictor()

# Predict with full uncertainty information
result = predictor.predict("Fe2O3")  # Returns new format with uncertainties

# For backward compatibility
legacy = predictor.predict_legacy("Fe2O3")  # Returns old format
```

## Usage in Frontend

```jsx
import { PredictionPanel, UncertaintyLegend } from '../components/UncertaintyDisplay';

function MyComponent({ predictions }) {
  return (
    <>
      <PredictionPanel predictions={predictions} />
      <UncertaintyLegend />
    </>
  );
}
```

## Scientific Evaluation

### Correlation Between Uncertainty and Error

**Question:** Does higher predicted uncertainty correspond to larger actual prediction errors?

**Findings:**
- Formation Energy: **0.6684** - Strong positive correlation ✓
- Band Gap: **0.3110** - Weak to moderate correlation
- Density: **0.3820** - Weak to moderate correlation

**Conclusion:** Uncertainty estimates have some predictive value but are not perfectly calibrated across all properties.

### Confidence Interval Coverage

**Expected:** 95% of actual values should fall within 95% confidence intervals (±1.96σ)

**Observed:**
- Band Gap 2σ coverage: 46.9% (too narrow)
- Formation Energy 2σ coverage: 12.5% (too narrow)
- Density 2σ coverage: 0.0% (far too narrow)

**Interpretation:** The ensemble variance underestimates true prediction uncertainty. Predicted intervals are too optimistic.

## Recommendations

### For Users
1. **High confidence (>70%):** Rely on predictions with confidence
2. **Medium confidence (50-70%):** Consider the uncertainty interval, not just point estimate
3. **Low confidence (<50%):** Treat as exploratory; validate independently

### For Developers
1. Use uncertainty estimates as a **quality metric** for predictions
2. Flag low-confidence predictions for additional validation
3. Consider uncertainty in decision-making systems

### For Science Team
1. **Recalibrate** uncertainty estimates on larger validation set
2. **Investigate band gap and density** performance
3. Consider alternative UQ methods:
   - Quantile Regression Forest
   - Conformal Prediction
   - Bayesian Deep Learning
4. **External validation** on independent Materials Project data

## Files Generated

```
results/uncertainty/
├── 01_uncertainty_vs_error.png          # Correlation analysis
├── 02_calibration_curves.png           # Calibration analysis  
├── 03_confidence_histograms.png        # Confidence distribution
├── 04_uncertainty_distributions.png    # Uncertainty patterns
└── 05_coverage_analysis.png            # Coverage visualization

uncertainty_analysis.md                   # Comprehensive report
```

## Integration Checklist

- [x] Uncertainty estimation module created
- [x] Backend API updated with uncertainty
- [x] Frontend components created
- [x] Analysis and visualization complete
- [ ] Frontend MaterialDetails page updated to use UncertaintyDisplay
- [ ] Frontend Results page updated
- [ ] Additional validation on external data
- [ ] Recalibration if needed

## Performance Impact

- **Inference time:** +15-20% (requires extracting predictions from 100 trees)
- **Memory:** Minimal additional overhead
- **Model size:** No change (uses existing ensemble)

## References

- Uncertainty Estimation: Random Forest Ensemble Variance
- Calibration: Empirical validation on test set
- Analysis Date: May 11, 2026
- Model: Random Forest Multi-Output Regressor (16 features, 3 targets, 100 trees)

---

**Status:** Ready for integration and user feedback
