import re
import joblib
import pandas as pd

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "datasets" / "materials.csv"
MODEL_PATH = Path(__file__).resolve().parent / "models" / "material_model.joblib"


def parse_composition(formula: str):
    pattern = r"([A-Z][a-z]?)(\d*)"
    matches = re.findall(pattern, formula)
    composition_dict = {}

    for element, count in matches:
        count = int(count) if count else 1
        composition_dict[element] = composition_dict.get(element, 0) + count

    return composition_dict


def build_feature_matrix(compositions):
    parsed = [parse_composition(comp) for comp in compositions]
    all_elements = sorted(set().union(*[d.keys() for d in parsed]))

    feature_rows = []
    for comp_dict in parsed:
        row = {el: comp_dict.get(el, 0) for el in all_elements}
        row["total_atoms"] = sum(comp_dict.values())
        feature_rows.append(row)

    return pd.DataFrame(feature_rows)


def main():
    df = pd.read_csv(DATA_PATH)

    required_cols = {"composition", "bandgap", "stability", "conductivity"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Dataset must contain columns: {required_cols}")

    X = build_feature_matrix(df["composition"])
    y = df[["bandgap", "stability", "conductivity"]]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = MultiOutputRegressor(
        RandomForestRegressor(n_estimators=200, random_state=42)
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    print("Model trained successfully!\n")

    print("Evaluation Metrics:")
    print("Bandgap MAE:", round(mean_absolute_error(y_test["bandgap"], y_pred[:, 0]), 4))
    print("Stability MAE:", round(mean_absolute_error(y_test["stability"], y_pred[:, 1]), 4))
    print("Conductivity MAE:", round(mean_absolute_error(y_test["conductivity"], y_pred[:, 2]), 4))

    print("Bandgap R2:", round(r2_score(y_test["bandgap"], y_pred[:, 0]), 4))
    print("Stability R2:", round(r2_score(y_test["stability"], y_pred[:, 1]), 4))
    print("Conductivity R2:", round(r2_score(y_test["conductivity"], y_pred[:, 2]), 4))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        {
            "model": model,
            "feature_columns": list(X.columns)
        },
        MODEL_PATH
    )

    print(f"\nModel saved at: {MODEL_PATH}")


if __name__ == "__main__":
    main()
