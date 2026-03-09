import random
import numpy as np
from typing import List, Dict
from backend.models.material_model import GeneratedMaterial
from backend.services.property_predictor import PropertyPredictor

class MaterialGenerator:
    def __init__(self):
        self.predictor = PropertyPredictor()
        self.elements = ["Li", "Na", "K", "O", "N", "C", "Si", "Fe", "Cu", "Al"]

    def generate(self, target_properties: Dict[str, float]) -> List[GeneratedMaterial]:
        """
        Generates novel material compositions and ranks them by similarity to target properties.
        """
        candidates = []
        # Generate a pool of 100 candidates
        for _ in range(100):
            num_elements = random.randint(2, 4)
            selected_elements = random.sample(self.elements, num_elements)
            
            composition_parts = []
            for el in selected_elements:
                amount = random.randint(1, 5)
                composition_parts.append(f"{el}{amount if amount > 1 else ''}")
            
            comp_str = "".join(composition_parts)
            predicted = self.predictor.predict(comp_str)
            
            # Calculate similarity score (1 - normalized Euclidean distance)
            # Normalize properties loosely for distance calculation
            dist = (
                ((predicted["bandgap"] - target_properties["bandgap"]) / 10)**2 +
                ((predicted["stability"] - target_properties["stability"]))**2 +
                ((np.log10(max(predicted["conductivity"], 1e-6)) - np.log10(max(target_properties["conductivity"], 1e-6))) / 5)**2
            )**0.5
            
            score = max(0, 1 - dist)
            
            candidates.append(GeneratedMaterial(
                composition=comp_str,
                bandgap=predicted["bandgap"],
                stability=predicted["stability"],
                score=round(float(score), 3)
            ))
            
        # Sort by score descending and return top 10
        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:10]
