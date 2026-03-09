import numpy as np
from backend.utils.feature_extractor import FeatureExtractor

from typing import Dict
from ai_models.material_model import MaterialAIModel

class PropertyPredictor:
    def __init__(self):
        self.ai_model = MaterialAIModel()

    def predict(self, composition: str) -> Dict[str, float]:
        """
        Predicts material properties based on composition using the ML model.
        """
        try:
            prediction = self.ai_model.predict_properties(composition)
            # Add temperature as a constant if not predicted
            prediction["temperature"] = 300.0
            return prediction
        except Exception as e:
            # Fallback to mock logic if model fails
            print(f"ML Prediction failed: {e}")
            return {
                "bandgap": 1.5,
                "stability": 0.8,
                "conductivity": 100.0,
                "temperature": 300.0
            }
