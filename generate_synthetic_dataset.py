#!/usr/bin/env python3
"""
Generate a synthetic materials dataset for testing the ML pipeline.

This creates a realistic materials dataset that matches the structure expected
by the feature engineering and training scripts.
"""

import json
import csv
import random
import logging
from pathlib import Path
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Common materials and their typical properties
SYNTHETIC_MATERIALS = [
    # Semiconductors
    ("Si", 1.1, -5.3, 2.33, 0.0),
    ("Ge", 0.66, -3.8, 5.33, 0.0),
    ("GaAs", 1.42, -6.1, 5.32, 0.0),
    ("InP", 1.35, -4.9, 4.81, 0.0),
    ("SiC", 3.2, -6.5, 3.21, 0.0),
    
    # Oxides
    ("Al2O3", 8.8, -17.5, 3.97, 0.0),
    ("TiO2", 3.0, -9.6, 4.26, 0.0),
    ("ZnO", 3.4, -3.6, 5.68, 0.0),
    ("MgO", 7.8, -15.2, 3.58, 0.0),
    ("SiO2", 8.9, -12.3, 2.20, 0.0),
    
    # Metals
    ("Cu", 0.0, -3.7, 8.96, 0.0),
    ("Al", 0.0, -3.2, 2.70, 0.0),
    ("Fe", 0.0, -2.1, 7.87, 0.0),
    ("Au", 0.0, -3.9, 19.3, 0.0),
    ("Ag", 0.0, -2.6, 10.5, 0.0),
    
    # Complex compounds
    ("NaCl", 8.5, -4.1, 2.16, 0.0),
    ("CaF2", 12.5, -16.2, 3.18, 0.0),
    ("diamond", 5.5, -2.9, 3.52, 0.0),
    ("graphite", 0.0, -1.5, 2.09, 0.0),
    ("Fe3O4", 0.5, -8.2, 5.18, 0.05),
    ("FeS2", 0.9, -2.3, 5.01, 0.0),
    ("CoO2", 1.8, -3.2, 4.58, 0.02),
    ("MoS2", 1.2, -3.8, 5.06, 0.0),
    ("WS2", 1.4, -4.1, 7.52, 0.0),
    ("LiF", 11.3, -6.8, 2.64, 0.0),
    
    # Perovskites
    ("CsPbI3", 1.5, -2.3, 4.10, 0.0),
    ("MAPbI3", 1.6, -2.5, 4.15, 0.0),
    ("SrTiO3", 3.2, -8.5, 5.11, 0.0),
    ("BaTiO3", 3.0, -9.1, 6.02, 0.0),
    
    # More complex materials
    ("Bi2Te3", 0.2, -0.8, 7.64, 0.0),
    ("Sb2Te3", 0.3, -1.1, 6.44, 0.0),
    ("Ga2O3", 4.8, -10.2, 6.0, 0.0),
    ("GeO2", 4.1, -7.5, 3.64, 0.0),
    ("SnO2", 3.6, -5.8, 7.00, 0.0),
    ("ZrO2", 5.0, -12.6, 6.1, 0.0),
    ("HfO2", 5.6, -13.1, 9.68, 0.0),
    ("La2O3", 6.0, -14.2, 6.51, 0.0),
    ("Y2O3", 5.8, -10.5, 5.01, 0.0),
]

# Elements and their approximate properties for feature engineering
ELEMENT_DATA = {
    "H": {"EN": 2.20, "radius": 0.53, "mass": 1.01, "IE": 13.6, "valence": 1, "d_electrons": 0, "f_electrons": 0},
    "C": {"EN": 2.55, "radius": 0.77, "mass": 12.01, "IE": 11.26, "valence": 4, "d_electrons": 0, "f_electrons": 0},
    "N": {"EN": 3.04, "radius": 0.71, "mass": 14.01, "IE": 14.53, "valence": 3, "d_electrons": 0, "f_electrons": 0},
    "O": {"EN": 3.44, "radius": 0.66, "mass": 16.00, "IE": 13.62, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "F": {"EN": 3.98, "radius": 0.64, "mass": 19.00, "IE": 17.42, "valence": 1, "d_electrons": 0, "f_electrons": 0},
    "S": {"EN": 2.58, "radius": 1.05, "mass": 32.06, "IE": 10.36, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "Si": {"EN": 1.90, "radius": 1.17, "mass": 28.09, "IE": 8.15, "valence": 4, "d_electrons": 0, "f_electrons": 0},
    "P": {"EN": 2.19, "radius": 1.07, "mass": 30.97, "IE": 10.49, "valence": 3, "d_electrons": 0, "f_electrons": 0},
    "Al": {"EN": 1.61, "radius": 1.43, "mass": 26.98, "IE": 5.99, "valence": 3, "d_electrons": 0, "f_electrons": 0},
    "Mg": {"EN": 1.31, "radius": 1.60, "mass": 24.31, "IE": 7.65, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "Ca": {"EN": 1.00, "radius": 1.97, "mass": 40.08, "IE": 6.11, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "Na": {"EN": 0.93, "radius": 1.86, "mass": 22.99, "IE": 5.14, "valence": 1, "d_electrons": 0, "f_electrons": 0},
    "K": {"EN": 0.82, "radius": 2.31, "mass": 39.10, "IE": 4.34, "valence": 1, "d_electrons": 0, "f_electrons": 0},
    "Cu": {"EN": 1.90, "radius": 1.32, "mass": 63.55, "IE": 7.73, "valence": 1, "d_electrons": 10, "f_electrons": 0},
    "Zn": {"EN": 1.65, "radius": 1.34, "mass": 65.38, "IE": 9.39, "valence": 2, "d_electrons": 10, "f_electrons": 0},
    "Fe": {"EN": 1.83, "radius": 1.24, "mass": 55.85, "IE": 7.87, "valence": 2, "d_electrons": 6, "f_electrons": 0},
    "Co": {"EN": 1.88, "radius": 1.25, "mass": 58.93, "IE": 7.88, "valence": 2, "d_electrons": 7, "f_electrons": 0},
    "Ni": {"EN": 1.91, "radius": 1.24, "mass": 58.69, "IE": 7.64, "valence": 2, "d_electrons": 8, "f_electrons": 0},
    "Ag": {"EN": 1.93, "radius": 1.45, "mass": 107.87, "IE": 7.58, "valence": 1, "d_electrons": 10, "f_electrons": 0},
    "Au": {"EN": 2.54, "radius": 1.44, "mass": 196.97, "IE": 9.22, "valence": 1, "d_electrons": 10, "f_electrons": 0},
    "Pb": {"EN": 1.87, "radius": 1.75, "mass": 207.20, "IE": 7.42, "valence": 2, "d_electrons": 10, "f_electrons": 0},
    "Ti": {"EN": 1.54, "radius": 1.47, "mass": 47.87, "IE": 6.82, "valence": 4, "d_electrons": 2, "f_electrons": 0},
    "Zr": {"EN": 1.33, "radius": 1.60, "mass": 91.22, "IE": 6.63, "valence": 4, "d_electrons": 2, "f_electrons": 0},
    "Hf": {"EN": 1.30, "radius": 1.59, "mass": 178.49, "IE": 7.0, "valence": 4, "d_electrons": 2, "f_electrons": 0},
    "V": {"EN": 1.63, "radius": 1.35, "mass": 50.94, "IE": 6.74, "valence": 3, "d_electrons": 3, "f_electrons": 0},
    "Cr": {"EN": 1.66, "radius": 1.29, "mass": 51.996, "IE": 6.77, "valence": 3, "d_electrons": 4, "f_electrons": 0},
    "Mo": {"EN": 2.16, "radius": 1.46, "mass": 95.95, "IE": 7.09, "valence": 4, "d_electrons": 4, "f_electrons": 0},
    "W": {"EN": 2.36, "radius": 1.47, "mass": 183.84, "IE": 7.98, "valence": 4, "d_electrons": 4, "f_electrons": 0},
    "Bi": {"EN": 2.02, "radius": 1.46, "mass": 208.98, "IE": 7.29, "valence": 3, "d_electrons": 10, "f_electrons": 0},
    "Sb": {"EN": 2.05, "radius": 1.45, "mass": 121.76, "IE": 8.64, "valence": 3, "d_electrons": 10, "f_electrons": 0},
    "Cs": {"EN": 0.79, "radius": 2.67, "mass": 132.91, "IE": 3.89, "valence": 1, "d_electrons": 0, "f_electrons": 0},
    "Ba": {"EN": 0.89, "radius": 2.22, "mass": 137.33, "IE": 5.21, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "Sr": {"EN": 0.95, "radius": 2.15, "mass": 87.62, "IE": 5.69, "valence": 2, "d_electrons": 0, "f_electrons": 0},
    "La": {"EN": 1.10, "radius": 1.87, "mass": 138.91, "IE": 5.58, "valence": 3, "d_electrons": 1, "f_electrons": 0},
    "Y": {"EN": 1.22, "radius": 1.80, "mass": 88.91, "IE": 6.38, "valence": 3, "d_electrons": 1, "f_electrons": 0},
    "Ge": {"EN": 2.01, "radius": 1.22, "mass": 72.64, "IE": 7.89, "valence": 4, "d_electrons": 10, "f_electrons": 0},
    "Te": {"EN": 2.10, "radius": 1.38, "mass": 127.60, "IE": 9.01, "valence": 2, "d_electrons": 10, "f_electrons": 0},
    "Ga": {"EN": 1.81, "radius": 1.41, "mass": 69.72, "IE": 5.999, "valence": 3, "d_electrons": 10, "f_electrons": 0},
    "In": {"EN": 1.78, "radius": 1.67, "mass": 114.82, "IE": 5.786, "valence": 3, "d_electrons": 10, "f_electrons": 0},
}


def generate_synthetic_materials(count: int = 500) -> List[Dict[str, Any]]:
    """Generate synthetic materials data."""
    materials = []
    
    for i in range(count):
        # Pick a base material and add some variation
        base_formula, base_bg, base_fe, base_density, base_eah = random.choice(SYNTHETIC_MATERIALS)
        
        # Add some noise to properties
        band_gap = max(0.0, base_bg + random.uniform(-0.5, 0.5))
        formation_energy = base_fe + random.uniform(-0.3, 0.3)
        density = base_density + random.uniform(-0.2, 0.2)
        energy_above_hull = max(0.0, base_eah + random.uniform(0, 0.1))
        
        material = {
            "material_id": f"mp-{1000000 + i}",
            "formula_pretty": base_formula,
            "band_gap": round(band_gap, 3),
            "formation_energy_per_atom": round(formation_energy, 4),
            "density": round(max(0.1, density), 3),
            "energy_above_hull": round(energy_above_hull, 4),
            "volume": round(random.uniform(10, 5000), 2),
            "elements": ",".join(sorted(set(c for c in base_formula if c.isupper()))),
            "nsites": random.randint(1, 50),
        }
        materials.append(material)
    
    return materials


def save_dataset(materials: List[Dict[str, Any]], output_file: str) -> None:
    """Save materials to CSV."""
    if not materials:
        logger.error("No materials to save")
        return
    
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    fieldnames = list(materials[0].keys())
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(materials)
    
    logger.info(f"✅ Saved {len(materials)} materials to {output_file}")


if __name__ == "__main__":
    logger.info("Generating synthetic materials dataset...")
    materials = generate_synthetic_materials(500)
    save_dataset(materials, "datasets/materials_large.csv")
    logger.info("Done!")
