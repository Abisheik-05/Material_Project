import random
import numpy as np
from typing import List, Dict
from backend.models.material_model import GeneratedMaterial
from backend.services.property_predictor import PropertyPredictor

import pandas as pd
import os

class MaterialGenerator:
    def __init__(self):
        self.predictor = PropertyPredictor()
        self.elements = ["Li", "Na", "K", "O", "N", "C", "Si", "Fe", "Cu", "Al"]
        self.known_materials = None
        try:
            # Predictor and Generator are in backend/services, so root is two levels up
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            dataset_path = os.path.join(base_dir, "datasets", "materials.csv")
            if os.path.exists(dataset_path):
                self.known_materials = pd.read_csv(dataset_path)
        except Exception as e:
            print(f"Novelty check disabled. Failed to load dataset: {e}")

    def _calculate_novelty(self, predicted_props: Dict[str, float]) -> float:
        if self.known_materials is None or self.known_materials.empty:
            return 0.85 # Default high novelty if no dataset

        min_dist = float('inf')
        for _, row in self.known_materials.iterrows():
            # Normalized Euclidean distance to known materials
            try:
                dist = (
                    ((predicted_props["bandgap"] - row["bandgap"]) / 10)**2 +
                    ((predicted_props["stability"] - row["stability"]))**2 +
                    ((np.log10(max(predicted_props["conductivity"], 1e-6)) - np.log10(max(row["conductivity"], 1e-6))) / 5)**2
                )**0.5
                if dist < min_dist:
                    min_dist = dist
            except:
                continue
        
        # Novelty is higher when distance to nearest known material is larger.
        # min_dist of 0 -> 0 novelty (exact match)
        # min_dist of > 1 -> ~0.99 novelty
        return float(1.0 - (1.0 / (1.0 + min_dist * 2)))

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
            novelty_score = self._calculate_novelty(predicted)
            
            candidates.append(GeneratedMaterial(
                composition=comp_str,
                bandgap=predicted["bandgap"],
                stability=predicted["stability"],
                conductivity=predicted["conductivity"],
                match_score=round(float(score), 3),
                novelty=round(float(novelty_score), 3)
            ))
            
        # Sort by match_score descending and return top 10
        candidates.sort(key=lambda x: x.match_score, reverse=True)
        return candidates[:10]
