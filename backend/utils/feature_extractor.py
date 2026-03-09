import re
from typing import Dict

class FeatureExtractor:
    ELEMENT_DATA = {
        "Li": {"weight": 6.94, "number": 3},
        "Na": {"weight": 22.99, "number": 11},
        "K": {"weight": 39.10, "number": 19},
        "O": {"weight": 16.00, "number": 8},
        "N": {"weight": 14.01, "number": 7},
        "C": {"weight": 12.01, "number": 6},
        "Si": {"weight": 28.09, "number": 14},
        "Fe": {"weight": 55.85, "number": 26},
        "Cu": {"weight": 63.55, "number": 29},
        "Al": {"weight": 26.98, "number": 13}
    }

    @staticmethod
    def extract_features(composition: str) -> Dict[str, float]:
        """
        Extracts advanced features from a chemical formula.
        Example: "Li2O" -> {"Li": 2.0, "O": 1.0, "total_atoms": 3.0, "atomic_ratio": 0.67, ...}
        """
        elements = re.findall(r'([A-Z][a-z]*)(\d*)', composition)
        counts = {}
        total_atoms = 0
        for element, count in elements:
            val = float(count) if count else 1.0
            counts[element] = val
            total_atoms += val
        
        features = {f"{el}_count": counts.get(el, 0.0) for el in FeatureExtractor.ELEMENT_DATA.keys()}
        features["total_atoms"] = total_atoms
        features["atomic_ratio"] = max(counts.values()) / total_atoms if total_atoms > 0 else 0
        
        # Periodic table features (weighted averages)
        avg_weight = 0
        avg_number = 0
        for el, count in counts.items():
            if el in FeatureExtractor.ELEMENT_DATA:
                avg_weight += (FeatureExtractor.ELEMENT_DATA[el]["weight"] * count) / total_atoms
                avg_number += (FeatureExtractor.ELEMENT_DATA[el]["number"] * count) / total_atoms
        
        features["avg_atomic_weight"] = avg_weight
        features["avg_atomic_number"] = avg_number
        
        return features

    @staticmethod
    def composition_to_vector(composition: str, all_elements: list) -> list:
        """
        Converts a composition into a numerical feature vector.
        """
        features = FeatureExtractor.extract_features(composition)
        # Order: Element counts -> total_atoms -> atomic_ratio -> avg_weight -> avg_number
        vector = [features[f"{el}_count"] for el in all_elements]
        vector.extend([
            features["total_atoms"],
            features["atomic_ratio"],
            features["avg_atomic_weight"],
            features["avg_atomic_number"]
        ])
        return vector
