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
                # Use nested structure keys: band_gap.value, formation_energy.value, density.value
                bandgap_val = predicted_props.get("band_gap", {}).get("value", 0) if isinstance(predicted_props.get("band_gap"), dict) else predicted_props.get("bandgap", 0)
                stability_val = predicted_props.get("formation_energy", {}).get("value", 0) if isinstance(predicted_props.get("formation_energy"), dict) else predicted_props.get("stability", 0)
                cond_val = predicted_props.get("density", {}).get("value", 1e-6) if isinstance(predicted_props.get("density"), dict) else predicted_props.get("conductivity", 1e-6)
                
                dist = (
                    ((bandgap_val - row.get("band_gap", row.get("bandgap", 0))) / 10)**2 +
                    ((stability_val - row.get("formation_energy", row.get("stability", 0))))**2 +
                    ((np.log10(max(cond_val, 1e-6)) - np.log10(max(row.get("density", row.get("conductivity", 1e-6)), 1e-6))) / 5)**2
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
            
            # Extract values from new format (with uncertainty)
            bandgap_val = predicted.get("band_gap", {}).get("value", 0) if isinstance(predicted.get("band_gap"), dict) else predicted.get("bandgap", 0)
            stability_val = predicted.get("formation_energy", {}).get("value", 0) if isinstance(predicted.get("formation_energy"), dict) else predicted.get("stability", 0)
            cond_val = predicted.get("density", {}).get("value", 1e-6) if isinstance(predicted.get("density"), dict) else predicted.get("conductivity", 1e-6)
            
            # Calculate similarity score (1 - normalized Euclidean distance)
            # Normalize properties loosely for distance calculation
            dist = (
                ((bandgap_val - target_properties["bandgap"]) / 10)**2 +
                ((stability_val - target_properties["stability"]))**2 +
                ((np.log10(max(cond_val, 1e-6)) - np.log10(max(target_properties["conductivity"], 1e-6))) / 5)**2
            )**0.5
            
            score = max(0, 1 - dist)
            
            # Prepare props dict for novelty calculation (use extracted values)
            props_for_novelty = {
                "band_gap": {"value": bandgap_val},
                "formation_energy": {"value": stability_val},
                "density": {"value": cond_val}
            }
            novelty_score = self._calculate_novelty(props_for_novelty)
            
            candidates.append(GeneratedMaterial(
                composition=comp_str,
                bandgap=bandgap_val,
                stability=stability_val,
                conductivity=cond_val,
                match_score=round(float(score), 3),
                novelty=round(float(novelty_score), 3)
            ))
            
        # Sort by match_score descending and return top 10
        candidates.sort(key=lambda x: x.match_score, reverse=True)
        return candidates[:10]
