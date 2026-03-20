import re
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "material_model.joblib"

bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
feature_columns = bundle["feature_columns"]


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

    def predict(self, composition: str):
        X = extract_features(composition)
        pred = model.predict(X)[0]

        return {
            "bandgap": float(round(pred[0], 3)),
            "stability": float(round(pred[1], 3)),
            # Use max(0, x) for physical boundaries if needed
            "conductivity": float(round(pred[2], 3)),
        }
