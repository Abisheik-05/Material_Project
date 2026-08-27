"""
Feature Engineering for Materials Dataset

Compute advanced features from material compositions using pymatgen and matminer.

Features computed:
- Element statistics: electronegativity, atomic radius, ionization energy, atomic mass
- Composition statistics: mean, std, min, max of element properties
- Periodic table properties: number of d-electrons, f-electrons, etc.
- Structural hints: filled d/f orbitals, transition metals count

Requirements:
- pymatgen: pip install pymatgen
- pandas: pip install pandas

Usage:
    python feature_engineering.py --input datasets/materials_large.csv \
                                  --output datasets/materials_features.csv
"""

import os
import sys
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ElementPropertyExtractor:
    """Extract and cache periodic table properties."""
    
    # Periodic table data (common elements)
    ELEMENT_DATA = {
        'H': {'EN': 2.20, 'radius': 0.53, 'mass': 1.008, 'IE': 13.60, 'valence': 1, 'd_electrons': 0, 'f_electrons': 0},
        'C': {'EN': 2.55, 'radius': 0.76, 'mass': 12.01, 'IE': 11.26, 'valence': 4, 'd_electrons': 0, 'f_electrons': 0},
        'N': {'EN': 3.04, 'radius': 0.71, 'mass': 14.01, 'IE': 14.53, 'valence': 5, 'd_electrons': 0, 'f_electrons': 0},
        'O': {'EN': 3.44, 'radius': 0.66, 'mass': 16.00, 'IE': 13.62, 'valence': 6, 'd_electrons': 0, 'f_electrons': 0},
        'Na': {'EN': 0.93, 'radius': 1.86, 'mass': 22.99, 'IE': 5.14, 'valence': 1, 'd_electrons': 0, 'f_electrons': 0},
        'Mg': {'EN': 1.31, 'radius': 1.60, 'mass': 24.30, 'IE': 7.65, 'valence': 2, 'd_electrons': 0, 'f_electrons': 0},
        'Al': {'EN': 1.61, 'radius': 1.43, 'mass': 26.98, 'IE': 6.82, 'valence': 3, 'd_electrons': 0, 'f_electrons': 0},
        'Si': {'EN': 1.90, 'radius': 1.17, 'mass': 28.08, 'IE': 8.15, 'valence': 4, 'd_electrons': 0, 'f_electrons': 0},
        'P': {'EN': 2.19, 'radius': 1.07, 'mass': 30.97, 'IE': 10.49, 'valence': 5, 'd_electrons': 0, 'f_electrons': 0},
        'S': {'EN': 2.58, 'radius': 1.05, 'mass': 32.06, 'IE': 10.36, 'valence': 6, 'd_electrons': 0, 'f_electrons': 0},
        'Cl': {'EN': 3.16, 'radius': 1.02, 'mass': 35.45, 'IE': 12.97, 'valence': 7, 'd_electrons': 0, 'f_electrons': 0},
        'K': {'EN': 0.82, 'radius': 2.27, 'mass': 39.10, 'IE': 4.34, 'valence': 1, 'd_electrons': 0, 'f_electrons': 0},
        'Ca': {'EN': 1.00, 'radius': 1.97, 'mass': 40.08, 'IE': 6.11, 'valence': 2, 'd_electrons': 0, 'f_electrons': 0},
        'Sc': {'EN': 1.36, 'radius': 1.64, 'mass': 44.96, 'IE': 6.54, 'valence': 3, 'd_electrons': 1, 'f_electrons': 0},
        'Ti': {'EN': 1.54, 'radius': 1.47, 'mass': 47.87, 'IE': 6.82, 'valence': 4, 'd_electrons': 2, 'f_electrons': 0},
        'V': {'EN': 1.63, 'radius': 1.35, 'mass': 50.94, 'IE': 6.74, 'valence': 5, 'd_electrons': 3, 'f_electrons': 0},
        'Cr': {'EN': 1.66, 'radius': 1.29, 'mass': 51.996, 'IE': 6.77, 'valence': 6, 'd_electrons': 4, 'f_electrons': 0},
        'Mn': {'EN': 1.55, 'radius': 1.39, 'mass': 54.94, 'IE': 7.43, 'valence': 7, 'd_electrons': 5, 'f_electrons': 0},
        'Fe': {'EN': 1.83, 'radius': 1.32, 'mass': 55.84, 'IE': 7.90, 'valence': 6, 'd_electrons': 6, 'f_electrons': 0},
        'Co': {'EN': 1.88, 'radius': 1.26, 'mass': 58.93, 'IE': 7.88, 'valence': 7, 'd_electrons': 7, 'f_electrons': 0},
        'Ni': {'EN': 1.91, 'radius': 1.24, 'mass': 58.69, 'IE': 7.64, 'valence': 8, 'd_electrons': 8, 'f_electrons': 0},
        'Cu': {'EN': 1.90, 'radius': 1.32, 'mass': 63.55, 'IE': 7.73, 'valence': 9, 'd_electrons': 9, 'f_electrons': 0},
        'Zn': {'EN': 1.65, 'radius': 1.22, 'mass': 65.38, 'IE': 9.39, 'valence': 10, 'd_electrons': 10, 'f_electrons': 0},
        'Ga': {'EN': 1.81, 'radius': 1.22, 'mass': 69.72, 'IE': 6.00, 'valence': 3, 'd_electrons': 10, 'f_electrons': 0},
        'Ge': {'EN': 2.01, 'radius': 1.20, 'mass': 72.63, 'IE': 7.90, 'valence': 4, 'd_electrons': 10, 'f_electrons': 0},
        'As': {'EN': 2.18, 'radius': 1.19, 'mass': 74.92, 'IE': 9.81, 'valence': 5, 'd_electrons': 10, 'f_electrons': 0},
        'Se': {'EN': 2.55, 'radius': 1.20, 'mass': 78.96, 'IE': 9.75, 'valence': 6, 'd_electrons': 10, 'f_electrons': 0},
        'Br': {'EN': 2.96, 'radius': 1.20, 'mass': 79.90, 'IE': 11.81, 'valence': 7, 'd_electrons': 10, 'f_electrons': 0},
        'Mo': {'EN': 2.16, 'radius': 1.47, 'mass': 95.95, 'IE': 7.09, 'valence': 6, 'd_electrons': 4, 'f_electrons': 0},
        'Ru': {'EN': 2.20, 'radius': 1.32, 'mass': 101.07, 'IE': 7.37, 'valence': 8, 'd_electrons': 8, 'f_electrons': 0},
        'Pd': {'EN': 2.20, 'radius': 1.37, 'mass': 106.42, 'IE': 8.34, 'valence': 10, 'd_electrons': 10, 'f_electrons': 0},
        'Ag': {'EN': 1.93, 'radius': 1.44, 'mass': 107.87, 'IE': 7.58, 'valence': 11, 'd_electrons': 9, 'f_electrons': 0},
        'Cd': {'EN': 1.69, 'radius': 1.41, 'mass': 112.41, 'IE': 8.99, 'valence': 12, 'd_electrons': 10, 'f_electrons': 0},
        'In': {'EN': 1.78, 'radius': 1.50, 'mass': 114.82, 'IE': 5.79, 'valence': 3, 'd_electrons': 10, 'f_electrons': 0},
        'Sn': {'EN': 1.96, 'radius': 1.40, 'mass': 118.71, 'IE': 7.34, 'valence': 4, 'd_electrons': 10, 'f_electrons': 0},
        'Sb': {'EN': 2.05, 'radius': 1.40, 'mass': 121.76, 'IE': 8.64, 'valence': 5, 'd_electrons': 10, 'f_electrons': 0},
        'Te': {'EN': 2.10, 'radius': 1.38, 'mass': 127.60, 'IE': 9.01, 'valence': 6, 'd_electrons': 10, 'f_electrons': 0},
        'I': {'EN': 2.66, 'radius': 1.39, 'mass': 126.90, 'IE': 10.45, 'valence': 7, 'd_electrons': 10, 'f_electrons': 0},
        'Ba': {'EN': 0.89, 'radius': 2.17, 'mass': 137.33, 'IE': 5.21, 'valence': 2, 'd_electrons': 0, 'f_electrons': 0},
        'La': {'EN': 1.10, 'radius': 1.88, 'mass': 138.91, 'IE': 5.58, 'valence': 3, 'd_electrons': 1, 'f_electrons': 0},
        'Ce': {'EN': 1.12, 'radius': 1.82, 'mass': 140.12, 'IE': 5.47, 'valence': 3, 'd_electrons': 1, 'f_electrons': 1},
        'Pr': {'EN': 1.13, 'radius': 1.82, 'mass': 140.91, 'IE': 5.42, 'valence': 3, 'd_electrons': 0, 'f_electrons': 2},
        'Nd': {'EN': 1.14, 'radius': 1.81, 'mass': 144.24, 'IE': 5.49, 'valence': 3, 'd_electrons': 0, 'f_electrons': 3},
        'Pb': {'EN': 2.02, 'radius': 1.75, 'mass': 207.2, 'IE': 7.42, 'valence': 4, 'd_electrons': 10, 'f_electrons': 10},
        'Bi': {'EN': 2.02, 'radius': 1.70, 'mass': 208.98, 'IE': 7.29, 'valence': 5, 'd_electrons': 10, 'f_electrons': 10},
    }
    
    @classmethod
    def get_property(cls, element: str, property_name: str) -> float:
        """Get property for element, with fallback."""
        if element in cls.ELEMENT_DATA:
            return cls.ELEMENT_DATA[element].get(property_name, np.nan)
        return np.nan


def parse_composition_string(formula: str) -> Dict[str, float]:
    """
    Parse chemical formula string to element counts.
    
    Args:
        formula: Formula string (e.g., "Fe2O3")
        
    Returns:
        Dictionary mapping element symbols to counts
    """
    import re
    
    composition = {}
    # Match element + optional count pattern
    pattern = r'([A-Z][a-z]?)(\d*)'
    matches = re.findall(pattern, formula)
    
    for element, count in matches:
        count = float(count) if count else 1.0
        composition[element] = composition.get(element, 0) + count
    
    return composition


def compute_composition_features(formula: str) -> Dict[str, float]:
    """
    Compute features from chemical formula.
    
    Args:
        formula: Chemical formula string
        
    Returns:
        Dictionary of computed features
    """
    composition = parse_composition_string(formula)
    
    if not composition:
        return {
            'mean_EN': np.nan,
            'std_EN': np.nan,
            'mean_radius': np.nan,
            'std_radius': np.nan,
            'mean_mass': np.nan,
            'std_mass': np.nan,
            'mean_IE': np.nan,
            'std_IE': np.nan,
            'mean_valence': np.nan,
            'total_d_electrons': np.nan,
            'total_f_electrons': np.nan,
            'n_elements': 0,
            'transition_metals': 0,
            'rare_earths': 0,
        }
    
    # Extract properties for all elements
    en_values = []
    radius_values = []
    mass_values = []
    ie_values = []
    valence_values = []
    
    d_electrons_total = 0
    f_electrons_total = 0
    transition_metals = 0
    rare_earths = 0
    
    # Rare earth elements (La-Lu + Sc, Y)
    rare_earth_set = {'La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu', 'Sc', 'Y'}
    transition_metal_set = {'Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn',
                           'Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd',
                           'La', 'Hf', 'Ta', 'W', 'Re', 'Os', 'Ir', 'Pt', 'Au', 'Hg'}
    
    for element, count in composition.items():
        # Electronegativity
        en = ElementPropertyExtractor.get_property(element, 'EN')
        if not np.isnan(en):
            en_values.extend([en] * int(count))
        
        # Atomic radius (Å)
        radius = ElementPropertyExtractor.get_property(element, 'radius')
        if not np.isnan(radius):
            radius_values.extend([radius] * int(count))
        
        # Atomic mass (amu)
        mass = ElementPropertyExtractor.get_property(element, 'mass')
        if not np.isnan(mass):
            mass_values.extend([mass] * int(count))
        
        # Ionization energy (eV)
        ie = ElementPropertyExtractor.get_property(element, 'IE')
        if not np.isnan(ie):
            ie_values.extend([ie] * int(count))
        
        # Valence electrons
        valence = ElementPropertyExtractor.get_property(element, 'valence')
        if not np.isnan(valence):
            valence_values.extend([valence] * int(count))
        
        # d and f electrons
        d_el = ElementPropertyExtractor.get_property(element, 'd_electrons')
        f_el = ElementPropertyExtractor.get_property(element, 'f_electrons')
        
        if not np.isnan(d_el):
            d_electrons_total += d_el * count
        if not np.isnan(f_el):
            f_electrons_total += f_el * count
        
        # Count transition metals and rare earths
        if element in transition_metal_set:
            transition_metals += 1
        if element in rare_earth_set:
            rare_earths += 1
    
    # Compute statistics
    features = {
        'mean_EN': np.mean(en_values) if en_values else np.nan,
        'std_EN': np.std(en_values) if len(en_values) > 1 else 0,
        'mean_radius': np.mean(radius_values) if radius_values else np.nan,
        'std_radius': np.std(radius_values) if len(radius_values) > 1 else 0,
        'mean_mass': np.mean(mass_values) if mass_values else np.nan,
        'std_mass': np.std(mass_values) if len(mass_values) > 1 else 0,
        'mean_IE': np.mean(ie_values) if ie_values else np.nan,
        'std_IE': np.std(ie_values) if len(ie_values) > 1 else 0,
        'mean_valence': np.mean(valence_values) if valence_values else np.nan,
        'total_d_electrons': d_electrons_total,
        'total_f_electrons': f_electrons_total,
        'n_elements': len(composition),
        'transition_metals': transition_metals,
        'rare_earths': rare_earths,
    }
    
    # Fill NaN with 0
    for key in features:
        if np.isnan(features[key]):
            features[key] = 0.0
    
    return features


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Compute advanced features from materials dataset"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="datasets/materials_large.csv",
        help="Input CSV file with materials data"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="datasets/materials_features.csv",
        help="Output CSV file with computed features"
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 60)
    logger.info("Feature Engineering Pipeline")
    logger.info("=" * 60)
    
    # Load dataset
    if not os.path.exists(args.input):
        logger.error(f"Input file not found: {args.input}")
        sys.exit(1)
    
    logger.info(f"Loading dataset from {args.input}...")
    df = pd.read_csv(args.input)
    logger.info(f"Loaded {len(df)} materials")
    
    # Compute features for each material
    logger.info("Computing features...")
    features_list = []
    
    for idx, row in df.iterrows():
        if idx % 500 == 0:
            logger.info(f"Processing material {idx}/{len(df)}...")
        
        formula = row.get('formula_pretty', '')
        features = compute_composition_features(formula)
        features_list.append(features)
    
    # Create features DataFrame
    features_df = pd.DataFrame(features_list)
    
    # Combine with original data
    result_df = pd.concat([df, features_df], axis=1)
    
    # Create output directory
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save result
    result_df.to_csv(args.output, index=False)
    logger.info(f"Features saved to {args.output}")
    
    # Print feature statistics
    logger.info("=" * 60)
    logger.info("Feature Statistics")
    logger.info("=" * 60)
    logger.info(f"\nDataset shape: {result_df.shape}")
    logger.info(f"Total columns: {len(result_df.columns)}")
    logger.info(f"\nNew feature columns ({len(features_df.columns)}):")
    for col in features_df.columns:
        logger.info(f"  {col}")
    
    logger.info("\nFeature value ranges:")
    for col in features_df.columns:
        if features_df[col].dtype in ['float64', 'int64']:
            logger.info(
                f"  {col}: [{features_df[col].min():.3f}, {features_df[col].max():.3f}], "
                f"mean={features_df[col].mean():.3f}"
            )
    
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
