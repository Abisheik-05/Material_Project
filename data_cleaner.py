#!/usr/bin/env python3
"""
Data Cleaning and Validation for Materials Science

Features:
- Remove null/missing values
- Remove duplicates
- Detect and remove outliers
- Validate physical property ranges
- Generate quality report
- Statistical analysis
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Any, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MaterialsDataCleaner:
    """Clean and validate materials data."""
    
    # Physical property ranges (realistic bounds)
    PROPERTY_RANGES = {
        "band_gap": (0.0, 20.0),  # eV
        "formation_energy_per_atom": (-10.0, 5.0),  # eV/atom
        "density": (0.5, 30.0),  # g/cm³
        "energy_above_hull": (0.0, 1.0),  # eV/atom
        "volume": (1.0, 10000.0),  # Ų
        "nsites": (1, 1000),  # atoms per cell
    }
    
    def __init__(self, df: pd.DataFrame):
        """Initialize cleaner with dataset."""
        self.df = df.copy()
        self.report = {
            "initial_count": len(df),
            "removed_nulls": 0,
            "removed_duplicates": 0,
            "removed_outliers": 0,
            "removed_invalid": 0,
            "final_count": 0,
            "issues": []
        }
    
    def remove_nulls(self) -> pd.DataFrame:
        """Remove rows with missing values."""
        initial = len(self.df)
        
        # Drop rows with any null values
        self.df = self.df.dropna()
        
        removed = initial - len(self.df)
        self.report["removed_nulls"] = removed
        logger.info(f"✓ Removed {removed} rows with null values")
        
        return self.df
    
    def remove_duplicates(self) -> pd.DataFrame:
        """Remove duplicate materials by material_id."""
        initial = len(self.df)
        
        # Keep first occurrence of each material_id
        self.df = self.df.drop_duplicates(subset=["material_id"], keep="first")
        
        removed = initial - len(self.df)
        self.report["removed_duplicates"] = removed
        logger.info(f"✓ Removed {removed} duplicate materials")
        
        return self.df
    
    def validate_property_ranges(self) -> pd.DataFrame:
        """Remove rows with physically impossible values."""
        initial = len(self.df)
        
        for prop, (min_val, max_val) in self.PROPERTY_RANGES.items():
            if prop not in self.df.columns:
                continue
            
            # Remove values outside range
            before = len(self.df)
            self.df = self.df[
                (self.df[prop] >= min_val) & (self.df[prop] <= max_val)
            ]
            removed = before - len(self.df)
            
            if removed > 0:
                logger.info(f"  {prop}: removed {removed} out-of-range values ({min_val}-{max_val})")
                self.report["issues"].append(f"{prop}: {removed} out-of-range")
        
        total_removed = initial - len(self.df)
        self.report["removed_invalid"] = total_removed
        logger.info(f"✓ Removed {total_removed} rows with invalid ranges")
        
        return self.df
    
    def remove_outliers_iqr(self, columns: List[str] = None, iqr_multiplier: float = 1.5) -> pd.DataFrame:
        """Remove statistical outliers using IQR method."""
        if columns is None:
            columns = [
                "band_gap",
                "formation_energy_per_atom",
                "density",
                "volume"
            ]
        
        initial = len(self.df)
        
        for col in columns:
            if col not in self.df.columns:
                continue
            
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - iqr_multiplier * IQR
            upper_bound = Q3 + iqr_multiplier * IQR
            
            before = len(self.df)
            self.df = self.df[
                (self.df[col] >= lower_bound) & (self.df[col] <= upper_bound)
            ]
            removed = before - len(self.df)
            
            if removed > 0:
                logger.info(f"  {col}: removed {removed} statistical outliers")
        
        total_removed = initial - len(self.df)
        self.report["removed_outliers"] = total_removed
        logger.info(f"✓ Removed {total_removed} statistical outliers")
        
        return self.df
    
    def clean(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Run complete cleaning pipeline."""
        logger.info(f"\n{'='*60}")
        logger.info("Data Cleaning Pipeline")
        logger.info(f"{'='*60}\n")
        
        logger.info(f"Initial dataset: {len(self.df)} materials")
        
        # Run cleaning steps
        self.remove_nulls()
        self.remove_duplicates()
        self.validate_property_ranges()
        self.remove_outliers_iqr()
        
        self.report["final_count"] = len(self.df)
        
        logger.info(f"\nFinal dataset: {len(self.df)} materials")
        logger.info(f"Retained: {100 * len(self.df) / self.report['initial_count']:.1f}%")
        
        return self.df, self.report


class DatasetAnalyzer:
    """Analyze dataset statistics and distributions."""
    
    def __init__(self, df: pd.DataFrame):
        """Initialize analyzer."""
        self.df = df
        self.statistics = {}
    
    def analyze(self) -> Dict[str, Any]:
        """Analyze dataset comprehensively."""
        logger.info(f"\n{'='*60}")
        logger.info("Dataset Analysis")
        logger.info(f"{'='*60}\n")
        
        stats = {
            "shape": self.df.shape,
            "total_materials": len(self.df),
            "element_diversity": self._analyze_elements(),
            "property_stats": self._analyze_properties(),
            "missing_values": self._analyze_missing(),
            "data_quality": self._assess_quality(),
        }
        
        self.statistics = stats
        return stats
    
    def _analyze_elements(self) -> Dict[str, Any]:
        """Analyze elemental composition."""
        all_elements = []
        for elements_str in self.df["elements"].dropna():
            all_elements.extend(elements_str.split(","))
        
        unique_elements = len(set(all_elements))
        
        logger.info(f"Elements: {unique_elements} unique elements found")
        
        return {
            "unique_count": unique_elements,
            "total_occurrences": len(all_elements),
            "avg_per_material": len(all_elements) / len(self.df) if len(self.df) > 0 else 0,
        }
    
    def _analyze_properties(self) -> Dict[str, Dict[str, float]]:
        """Analyze property distributions."""
        properties = {
            "band_gap": {},
            "formation_energy_per_atom": {},
            "density": {},
            "energy_above_hull": {},
            "volume": {},
            "nsites": {},
        }
        
        for prop in properties.keys():
            if prop not in self.df.columns:
                continue
            
            data = self.df[prop].dropna()
            properties[prop] = {
                "mean": float(data.mean()),
                "median": float(data.median()),
                "std": float(data.std()),
                "min": float(data.min()),
                "max": float(data.max()),
                "q25": float(data.quantile(0.25)),
                "q75": float(data.quantile(0.75)),
                "count": int(len(data)),
                "missing": int(len(self.df) - len(data)),
            }
            
            logger.info(f"{prop}: mean={properties[prop]['mean']:.4f}, "
                       f"std={properties[prop]['std']:.4f}, "
                       f"range=[{properties[prop]['min']:.4f}, {properties[prop]['max']:.4f}]")
        
        return properties
    
    def _analyze_missing(self) -> Dict[str, int]:
        """Analyze missing values."""
        missing = self.df.isnull().sum().to_dict()
        
        logger.info("\nMissing values:")
        for col, count in missing.items():
            if count > 0:
                pct = 100 * count / len(self.df)
                logger.info(f"  {col}: {count} ({pct:.2f}%)")
        
        return missing
    
    def _assess_quality(self) -> Dict[str, Any]:
        """Assess overall data quality."""
        total_cells = self.df.shape[0] * self.df.shape[1]
        missing_cells = self.df.isnull().sum().sum()
        completeness = 100 * (1 - missing_cells / total_cells) if total_cells > 0 else 0
        
        logger.info(f"\nData quality: {completeness:.1f}% complete")
        
        return {
            "completeness_pct": completeness,
            "total_cells": total_cells,
            "missing_cells": missing_cells,
        }


def clean_and_analyze_dataset(input_file: str, output_file: str) -> Tuple[pd.DataFrame, Dict[str, Any], Dict[str, Any]]:
    """Complete cleaning and analysis pipeline."""
    
    # Load
    logger.info(f"Loading dataset from {input_file}...")
    df = pd.read_csv(input_file)
    
    # Clean
    cleaner = MaterialsDataCleaner(df)
    df_clean, clean_report = cleaner.clean()
    
    # Analyze
    analyzer = DatasetAnalyzer(df_clean)
    analysis_stats = analyzer.analyze()
    
    # Save
    logger.info(f"\nSaving cleaned dataset to {output_file}...")
    df_clean.to_csv(output_file, index=False)
    logger.info(f"✓ Saved {len(df_clean)} materials")
    
    return df_clean, clean_report, analysis_stats


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python data_cleaner.py <input.csv> <output.csv>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    df, clean_report, stats = clean_and_analyze_dataset(input_file, output_file)
    
    print("\n" + "="*60)
    print("CLEANING REPORT")
    print("="*60)
    for key, value in clean_report.items():
        print(f"{key}: {value}")
