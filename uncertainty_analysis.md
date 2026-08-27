# UNCERTAINTY QUANTIFICATION REPORT

**Analysis Date:** May 11, 2026
**Method:** Random Forest Ensemble Variance
**Test Set Size:** 64 samples
**Confidence Level:** 95%

---

## EXECUTIVE SUMMARY

This report presents uncertainty quantification (UQ) for materials property predictions.

**Key Findings:**

- **band_gap:** Uncertainty moderately correlates with error (r=0.311) [CAUTION]
- **formation_energy_per_atom:** Uncertainty strongly correlates with error (r=0.668) [OK]
- **density:** Uncertainty moderately correlates with error (r=0.382) [CAUTION]

---

## CALIBRATION ANALYSIS

Evaluates whether predicted uncertainty matches observed error magnitudes.

### band_gap

| Metric | Value | Expected | Status |
|--------|-------|----------|--------|
| Coverage (2s) | 46.9% | 95.5% | [CAUTION] |
| Coverage (3s) | 70.3% | 99.7% | [CAUTION] |
| Uncertainty-Error Correlation | 0.3110 | >0.5 (ideal) | [CAUTION] |

### formation_energy_per_atom

| Metric | Value | Expected | Status |
|--------|-------|----------|--------|
| Coverage (2s) | 12.5% | 95.5% | [CAUTION] |
| Coverage (3s) | 17.2% | 99.7% | [CAUTION] |
| Uncertainty-Error Correlation | 0.6684 | >0.5 (ideal) | [OK] |

### density

| Metric | Value | Expected | Status |
|--------|-------|----------|--------|
| Coverage (2s) | 0.0% | 95.5% | [CAUTION] |
| Coverage (3s) | 0.0% | 99.7% | [CAUTION] |
| Uncertainty-Error Correlation | 0.3820 | >0.5 (ideal) | [CAUTION] |

---

## DETAILED UNCERTAINTY ANALYSIS

### band_gap

**Summary Statistics:**

- Mean Prediction: 0.028821
- Mean Error: 1.661305
- Mean Uncertainty: 0.787929
- Std Uncertainty: 0.180989
- Uncertainty Range: [0.410781, 1.112943]

**Correlation:** 0.3110

**Binned Error Analysis:**

- **Low Uncertainty** (18 samples)
  - Mean Error: 1.228038
  - Max Error: 3.595181
  - Mean Uncertainty: 0.720986

- **Medium Uncertainty** (16 samples)
  - Mean Error: 2.200666
  - Max Error: 3.953132
  - Mean Uncertainty: 0.837529

- **High Uncertainty** (16 samples)
  - Mean Error: 2.058866
  - Max Error: 3.991771
  - Mean Uncertainty: 1.027986

### formation_energy_per_atom

**Summary Statistics:**

- Mean Prediction: 0.028069
- Mean Error: 4.472455
- Mean Uncertainty: 0.783064
- Std Uncertainty: 0.181638
- Uncertainty Range: [0.426473, 1.123303]

**Correlation:** 0.6684

**Binned Error Analysis:**

- **Low Uncertainty** (14 samples)
  - Mean Error: 2.572012
  - Max Error: 6.314424
  - Mean Uncertainty: 0.697886

- **Medium Uncertainty** (17 samples)
  - Mean Error: 4.813643
  - Max Error: 7.525415
  - Mean Uncertainty: 0.827109

- **High Uncertainty** (17 samples)
  - Mean Error: 7.002255
  - Max Error: 9.787332
  - Mean Uncertainty: 1.021992

### density

**Summary Statistics:**

- Mean Prediction: 0.028363
- Mean Error: 5.468246
- Mean Uncertainty: 0.780431
- Std Uncertainty: 0.184142
- Uncertainty Range: [0.430097, 1.119412]

**Correlation:** 0.3820

**Binned Error Analysis:**

- **Low Uncertainty** (16 samples)
  - Mean Error: 6.064626
  - Max Error: 7.742892
  - Mean Uncertainty: 0.710343

- **Medium Uncertainty** (16 samples)
  - Mean Error: 5.524623
  - Max Error: 9.092457
  - Mean Uncertainty: 0.835345

- **High Uncertainty** (16 samples)
  - Mean Error: 6.217565
  - Max Error: 10.497426
  - Mean Uncertainty: 1.027718

---

## METHODOLOGY

**Uncertainty Estimation Approach:**

1. **Ensemble Variance:** Extract predictions from all trees in Random Forest
2. **Std Dev:** Compute standard deviation across tree predictions
3. **Calibration:** Empirically validate uncertainty vs actual error on test set
4. **Coverage:** Assess confidence interval coverage (% of actuals within bounds)

**Confidence Intervals:**

- Point estimate: Mean of tree predictions
- Uncertainty: Std dev across tree predictions
- 95% CI: prediction +/- 1.96 * uncertainty
- Confidence Score: 1 - (uncertainty / max_uncertainty)

---

## CONCLUSIONS

### [WARNING] UNCERTAINTY ESTIMATES NEED INVESTIGATION

Some properties show weak correlation between uncertainty and error.

**Recommendations:**
1. Investigate which samples have high uncertainty but low error
2. Consider alternative uncertainty quantification methods
3. Validate on external independent dataset before deployment

---

## GENERATED VISUALIZATIONS

Five publication-quality figures have been generated:

1. **Uncertainty vs Error**: Scatter plots showing correlation between predicted uncertainty and actual error
2. **Calibration Curves**: Rolling average analysis comparing predicted vs observed error
3. **Confidence Histograms**: Distribution of confidence scores across test set
4. **Uncertainty Distributions**: How uncertainty varies across prediction range
5. **Coverage Analysis**: Actual vs predicted values with 95% confidence intervals

All figures saved in `results/uncertainty/` at 300 DPI for publication.

---

**Analysis Complete** | May 11, 2026
