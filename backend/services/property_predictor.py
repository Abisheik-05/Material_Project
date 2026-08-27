import re
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List

# Add uncertainty estimation
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from uncertainty_estimation import UncertaintyEstimator

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "material_model_v2.joblib"

bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
feature_columns = bundle["feature_columns"]
target_columns = bundle["target_columns"]
scaler = bundle["scaler"]

# Initialize uncertainty estimator
uncertainty_estimator = UncertaintyEstimator(str(MODEL_PATH))


def parse_composition(formula: str):
    pattern = r"([A-Z][a-z]?)(\d*)"
    matches = re.findall(pattern, formula)
    composition_dict = {}

    for element, count in matches:
        count = int(count) if count else 1
        composition_dict[element] = composition_dict.get(element, 0) + count

    return composition_dict


def extract_features(composition: str):
    comp_dict = parse_composition(composition)

    row = {col: 0 for col in feature_columns}
    for el, count in comp_dict.items():
        if el in row:
            row[el] = count

    if "total_atoms" in row:
        row["total_atoms"] = sum(comp_dict.values())

    return pd.DataFrame([row])


class PropertyPredictor:
    def __init__(self):
        # Model is loaded globally in this module now
        pass

    def predict(self, composition: str) -> Dict:
        """
        Predict material properties with uncertainty estimates.
        
        Returns:
            Dictionary with predictions, uncertainties, and confidence scores
        """
        X_df = extract_features(composition)
        
        # Scale features using the saved scaler
        X_scaled = scaler.transform(X_df)
        
        # Get predictions with uncertainties
        result = uncertainty_estimator.predict_with_intervals(X_scaled, confidence_level=0.95)
        
        pred = result['predictions'][0]
        unc = result['uncertainties'][0]
        conf = result['confidence_scores'][0]
        lower = result['lower_bounds'][0]
        upper = result['upper_bounds'][0]
        
        # Map to property names
        return {
            "band_gap": {
                "value": float(round(pred[0], 4)),
                "uncertainty": float(round(unc[0], 4)),
                "confidence": float(round(conf[0], 3)),
                "lower_bound": float(round(lower[0], 4)),
                "upper_bound": float(round(upper[0], 4)),
                "unit": "eV"
            },
            "formation_energy": {
                "value": float(round(pred[1], 4)),
                "uncertainty": float(round(unc[1], 4)),
                "confidence": float(round(conf[1], 3)),
                "lower_bound": float(round(lower[1], 4)),
                "upper_bound": float(round(upper[1], 4)),
                "unit": "eV/atom"
            },
            "density": {
                "value": float(round(pred[2], 4)),
                "uncertainty": float(round(unc[2], 4)),
                "confidence": float(round(conf[2], 3)),
                "lower_bound": float(round(lower[2], 4)),
                "upper_bound": float(round(upper[2], 4)),
                "unit": "g/cm³"
            }
        }
    
    def predict_legacy(self, composition: str):
        """Legacy predict method for backward compatibility."""
        result = self.predict(composition)
        return {
            "bandgap": result["band_gap"]["value"],
            "stability": result["formation_energy"]["value"],
            "conductivity": result["density"]["value"],
        }
