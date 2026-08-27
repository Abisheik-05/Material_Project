# COMPREHENSIVE RESIDUAL ANALYSIS REPORT

**Analysis Date:** May 11, 2026  
**Model:** Random Forest Multi-Output Regressor  
**Test Set Size:** 64 samples  
**Targets:** 3 properties (band_gap, formation_energy_per_atom, density)  

---

## EXECUTIVE SUMMARY

This report presents a detailed residual analysis of the trained ML model.
Analysis covers:
- Predicted vs actual property values
- Residual distributions and normality
- Heteroscedasticity (non-constant variance)
- Outlier identification and impact
- Sample dependence (error concentration)
- Evidence of overfitting or instability

---

## RESIDUAL STATISTICS

### band_gap

| Metric | Value |
|--------|-------|
| Mean Residual | -0.115905 |
| Std Dev | 0.311678 |
| Min | -0.870557 |
| Max | +0.599483 |
| Skewness | +0.0165 |
| Kurtosis | -0.5382 |
| MAE | 0.272002 |
| RMSE | 0.332532 |
| Outliers (3s) | 0 (0.0%) |

[WARNING] **Mean ≠ 0:** Systematic bias detected (-0.115905)

[OK] **Skewness < 0.5:** Approximately symmetric

### formation_energy_per_atom

| Metric | Value |
|--------|-------|
| Mean Residual | +0.006102 |
| Std Dev | 0.195674 |
| Min | -0.325186 |
| Max | +0.424282 |
| Skewness | +0.3918 |
| Kurtosis | -0.6726 |
| MAE | 0.159219 |
| RMSE | 0.195769 |
| Outliers (3s) | 0 (0.0%) |

[WARNING] **Mean ≠ 0:** Systematic bias detected (+0.006102)

[OK] **Skewness < 0.5:** Approximately symmetric

### density

| Metric | Value |
|--------|-------|
| Mean Residual | -0.002955 |
| Std Dev | 0.125781 |
| Min | -0.215761 |
| Max | +0.256197 |
| Skewness | +0.0385 |
| Kurtosis | -0.8762 |
| MAE | 0.104074 |
| RMSE | 0.125816 |
| Outliers (3s) | 0 (0.0%) |

[WARNING] **Mean ≠ 0:** Systematic bias detected (-0.002955)

[OK] **Skewness < 0.5:** Approximately symmetric

---

## HETEROSCEDASTICITY ANALYSIS

Test: Spearman correlation between |residuals| and |predictions|

### band_gap

- Correlation: +0.3451
- P-value: 0.005220
- Status: DETECTED

[WARNING] **Conclusion:** Non-constant variance detected (heteroscedasticity)

### formation_energy_per_atom

- Correlation: -0.0011
- P-value: 0.993410
- Status: NOT DETECTED

[OK] **Conclusion:** Constant variance assumption holds

### density

- Correlation: +0.1295
- P-value: 0.307826
- Status: NOT DETECTED

[OK] **Conclusion:** Constant variance assumption holds

---

## OUTLIER ANALYSIS

### band_gap

- Outlier threshold (3s): +/-0.9350
- Outliers identified: 0

[OK] **Conclusion:** No extreme outliers (all residuals within 3s)

### formation_energy_per_atom

- Outlier threshold (3s): +/-0.5870
- Outliers identified: 0

[OK] **Conclusion:** No extreme outliers (all residuals within 3s)

### density

- Outlier threshold (3s): +/-0.3773
- Outliers identified: 0

[OK] **Conclusion:** No extreme outliers (all residuals within 3s)

---

## SAMPLE DEPENDENCE ANALYSIS

Question: Do a few samples account for most of the error?

### band_gap

- Samples for 50% of error: 10 (15.6%)
- Samples for 70% of error: 18 (28.1%)
- Samples for 90% of error: 32 (50.0%)

[OK] **Conclusion:** Error well-distributed across samples (healthy)

### formation_energy_per_atom

- Samples for 50% of error: 10 (15.6%)
- Samples for 70% of error: 17 (26.6%)
- Samples for 90% of error: 30 (46.9%)

[OK] **Conclusion:** Error well-distributed across samples (healthy)

### density

- Samples for 50% of error: 12 (18.8%)
- Samples for 70% of error: 18 (28.1%)
- Samples for 90% of error: 30 (46.9%)

[OK] **Conclusion:** Error well-distributed across samples (healthy)

---

## OVERFITTING ASSESSMENT

Evidence to consider:

**Test Set Performance:**
- Overall R²: 0.9724

**Cross-Validation Performance:**
- Mean R²: 0.9657
- Std Dev: 0.0123
- Individual folds: ['0.9753', '0.9743', '0.9714', '0.9420', '0.9656']

[OK] **CV vs Test R² difference:** +0.0067 (< 0.02) -> Minimal overfitting

**Residual Pattern Analysis:**

[WARNING] **Residuals:** Show concerning patterns (investigate further)

---

## CONCLUSIONS

[WARNING] **Overall Assessment: GENERALLY GOOD WITH MINOR CONCERNS**

The model performs well but shows some signs of moderate overfitting.
Validate on truly external data to confirm generalization.

---

**Analysis Complete** | May 11, 2026
