import pandas as pd
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestRegressor
from backend.utils.feature_extractor import FeatureExtractor

# Use absolute path for dataset and model storage
DATASET_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend', 'datasets', 'materials_dataset.csv'))
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'material_model.joblib'))

# Elements to track (for feature vector)
ALL_ELEMENTS = ["Li", "Na", "K", "O", "N", "C", "Si", "Fe", "Cu", "Al"]

class MaterialAIModel:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False

    def train_model(self):
        """Trains the Random Forest model using the CSV dataset."""
        if not os.path.exists(DATASET_PATH):
            print(f"Dataset not found at {DATASET_PATH}")
            return

        df = pd.read_csv(DATASET_PATH)
        
        # Prepare features
        X = []
        for composition in df['composition']:
            X.append(FeatureExtractor.composition_to_vector(composition, ALL_ELEMENTS))
        
        # Prepare targets
        y = df[['bandgap', 'stability', 'conductivity']]
        
        self.model.fit(X, y)
        self.is_trained = True
        
        # Save model
        joblib.dump(self.model, MODEL_PATH)
        print("Model trained and saved.")

    def predict_properties(self, composition: str):
        """Predicts properties for a given composition formula."""
        if not self.is_trained:
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
                self.is_trained = True
            else:
                self.train_model()

        features = FeatureExtractor.composition_to_vector(composition, ALL_ELEMENTS)
        prediction = self.model.predict([features])[0]
        
        return {
            "bandgap": round(prediction[0], 2),
            "stability": round(prediction[1], 2),
            "conductivity": round(prediction[2], 2)
        }

if __name__ == "__main__":
    # Test training
    ai_model = MaterialAIModel()
    ai_model.train_model()
    test_comp = "Fe2Ni1"
    print(f"Prediction for {test_comp}: {ai_model.predict_properties(test_comp)}")
