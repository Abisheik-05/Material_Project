"""
Fetch Materials Project Dataset for ML Training

This script downloads high-quality materials data from the Materials Project API,
applies validation and cleaning, and saves to CSV for ML training.

Requirements:
- mp-api: pip install mp-api
- pymatgen: pip install pymatgen
- pandas: pip install pandas

Usage:
    python fetch_materials_dataset.py --api-key YOUR_API_KEY --output datasets/materials_large.csv
"""

import json
import os
import sys
import time
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import pandas as pd
import numpy as np
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_mp_api_key(api_key: Optional[str] = None) -> str:
    """Get Materials Project API key from argument, .env, or environment."""
    if api_key:
        return api_key
    
    load_dotenv()
    api_key = os.getenv("MP_API_KEY")
    
    if not api_key:
        raise ValueError(
            "MP_API_KEY not found. Provide via --api-key flag or set MP_API_KEY in .env"
        )
    return api_key


class MaterialsProjectDataFetcher:
    """Fetch and validate materials data from Materials Project API."""
    
    def __init__(self, api_key: str, checkpoint_file: str = "mp_checkpoint.json"):
        """
        Initialize fetcher.
        
        Args:
            api_key: Materials Project API key
            checkpoint_file: Path to checkpoint file for resuming downloads
        """
        self.api_key = api_key
        self.checkpoint_file = checkpoint_file
        self.checkpoint = self._load_checkpoint()
        self.materials = []
        
    def _load_checkpoint(self) -> Dict[str, Any]:
        """Load checkpoint if exists."""
        if os.path.exists(self.checkpoint_file):
            try:
                with open(self.checkpoint_file) as f:
                    checkpoint = json.load(f)
                logger.info(f"Loaded checkpoint: {len(checkpoint.get('materials', []))} materials fetched")
                return checkpoint
            except Exception as e:
                logger.warning(f"Failed to load checkpoint: {e}")
        
        return {
            "materials": [],
            "last_fetch_time": None,
            "total_requested": 0,
            "errors": []
        }
    
    def _save_checkpoint(self) -> None:
        """Save checkpoint for recovery."""
        self.checkpoint["materials"] = self.materials
        self.checkpoint["last_fetch_time"] = datetime.now().isoformat()
        
        with open(self.checkpoint_file, "w") as f:
            json.dump(self.checkpoint, f, indent=2)
        
        logger.info(f"Checkpoint saved: {len(self.materials)} materials")
    
    def fetch_materials(self, num_materials: int = 5000) -> List[Dict[str, Any]]:
        """
        Fetch materials from Materials Project API.
        
        Args:
            num_materials: Target number of materials to fetch
            
        Returns:
            List of material dictionaries
        """
        try:
            from mp_api.client import MPRester
        except ImportError:
            raise ImportError("mp-api not installed. Run: pip install mp-api")
        
        logger.info(f"Starting fetch for ~{num_materials} materials...")
        
        # Resume from checkpoint if available
        start_idx = len(self.materials)
        
        try:
            with MPRester(self.api_key) as mpr:
                logger.info("Connected to Materials Project API")
                
                # Define fields to fetch (from current API)
                fields = [
                    "material_id",
                    "formula_pretty",
                    "band_gap",
                    "formation_energy_per_atom",
                    "density",
                    "energy_above_hull",
                    "volume",
                    "elements",
                    "nsites",
                    "structure",
                    "symmetry",
                ]
                
                # Fetch in batches with rate limiting
                batch_size = 100
                fetched_count = start_idx
                max_attempts = 3
                
                # Fetch all materials with diverse properties
                attempt = 0
                success = False
                
                while attempt < max_attempts and not success:
                    try:
                        # Use the paginated search with the new API format
                        # Search for all materials with diverse properties
                        docs = mpr.materials.summary.search(
                            fields=fields,
                        )
                        
                        logger.info(f"Retrieved material results from API")
                        
                        # Convert generator/list to processable format and limit to requested
                        material_count = 0
                        for doc in docs:
                            if len(self.materials) >= num_materials:
                                logger.info(f"Reached target of {num_materials} materials, stopping fetch")
                                break
                                
                            material_dict = self._extract_material_data(doc)
                            if material_dict:
                                self.materials.append(material_dict)
                                material_count += 1
                            
                            # Rate limiting & progress every 100 materials
                            if len(self.materials) % 100 == 0:
                                logger.info(
                                    f"Fetched {len(self.materials)} materials "
                                    f"({material_count} processed)"
                                )
                                time.sleep(0.2)
                        
                        logger.info(f"Fetched {len(self.materials)} materials total")
                        success = True
                            
                    except Exception as e:
                        attempt += 1
                        logger.warning(
                            f"Fetch error (attempt {attempt}/{max_attempts}): {e}"
                        )
                        if attempt < max_attempts:
                            wait_time = 2 ** attempt
                            logger.info(f"Retrying after {wait_time}s...")
                            time.sleep(wait_time)
                        else:
                            error_msg = f"Failed to fetch materials: {str(e)}"
                            self.checkpoint["errors"].append(error_msg)
                            logger.error(error_msg)
                            raise
                
                # Save checkpoint after successful fetch
                self._save_checkpoint()
                
        except Exception as e:
            logger.error(f"Fatal error during fetch: {e}")
            self._save_checkpoint()
            raise
        
        return self.materials
    
    @staticmethod
    def _extract_material_data(doc: Any) -> Optional[Dict[str, Any]]:
        """
        Extract relevant fields from Materials Project document.
        
        Args:
            doc: Materials Project material document
            
        Returns:
            Dictionary with extracted data, or None if invalid
        """
        try:
            # Extract basic information
            data = {
                "material_id": str(doc.material_id) if hasattr(doc, "material_id") else None,
                "formula_pretty": doc.formula_pretty if hasattr(doc, "formula_pretty") else None,
                "band_gap": float(doc.band_gap) if hasattr(doc, "band_gap") and doc.band_gap else None,
                "formation_energy_per_atom": (
                    float(doc.formation_energy_per_atom)
                    if hasattr(doc, "formation_energy_per_atom") and doc.formation_energy_per_atom
                    else None
                ),
                "density": float(doc.density) if hasattr(doc, "density") and doc.density else None,
                "energy_above_hull": (
                    float(doc.energy_above_hull)
                    if hasattr(doc, "energy_above_hull") and doc.energy_above_hull
                    else None
                ),
                "volume": float(doc.volume) if hasattr(doc, "volume") and doc.volume else None,
                "nsites": int(doc.nsites) if hasattr(doc, "nsites") and doc.nsites else None,
                "elements": (
                    ",".join(sorted(doc.elements))
                    if hasattr(doc, "elements") and doc.elements
                    else None
                ),
            }
            
            # Validate minimum requirements
            if not data["material_id"] or not data["formula_pretty"]:
                return None
            
            return data
            
        except Exception as e:
            logger.debug(f"Error extracting material data: {e}")
            return None


class DatasetCleaner:
    """Clean and validate materials dataset."""
    
    @staticmethod
    def clean_dataset(materials: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Clean and validate materials dataset.
        
        Args:
            materials: List of material dictionaries
            
        Returns:
            Cleaned pandas DataFrame
        """
        logger.info(f"Starting cleanup of {len(materials)} materials...")
        
        df = pd.DataFrame(materials)
        initial_count = len(df)
        
        # 1. Remove duplicates by material_id
        df = df.drop_duplicates(subset=["material_id"], keep="first")
        logger.info(f"After removing duplicates: {len(df)} materials")
        
        # 2. Remove rows with critical missing values
        df = df.dropna(subset=["material_id", "formula_pretty", "band_gap"])
        logger.info(f"After removing rows with missing critical values: {len(df)} materials")
        
        # 3. Remove unrealistic values
        # Band gap should be between -5 and 15 eV (extreme but realistic)
        df = df[(df["band_gap"] >= -5) & (df["band_gap"] <= 15)]
        logger.info(f"After removing unrealistic band gaps: {len(df)} materials")
        
        # Formation energy: typically -10 to +5 eV/atom
        if "formation_energy_per_atom" in df.columns:
            df = df[(df["formation_energy_per_atom"] >= -10) & (df["formation_energy_per_atom"] <= 5)]
        logger.info(f"After filtering formation energy: {len(df)} materials")
        
        # Density: typically 0.1 to 30 g/cm³
        if "density" in df.columns:
            df = df[(df["density"] >= 0.1) & (df["density"] <= 30)]
        logger.info(f"After filtering density: {len(df)} materials")
        
        # Energy above hull: typically 0 to 1 eV/atom
        if "energy_above_hull" in df.columns:
            df = df[(df["energy_above_hull"] >= 0) & (df["energy_above_hull"] <= 1)]
        logger.info(f"After filtering energy above hull: {len(df)} materials")
        
        # Volume: typically 1 to 10000 Ų
        if "volume" in df.columns:
            df = df[(df["volume"] >= 1) & (df["volume"] <= 10000)]
        logger.info(f"After filtering volume: {len(df)} materials")
        
        # 4. Fill NaN values for less critical columns
        fill_values = {
            "formation_energy_per_atom": df["formation_energy_per_atom"].median(),
            "density": df["density"].median(),
            "energy_above_hull": 0.0,  # Stable materials default to 0
            "volume": df["volume"].median(),
            "nsites": df["nsites"].median(),
            "crystal_system": "unknown",
            "spacegroup": "unknown",
        }
        
        for col, val in fill_values.items():
            if col in df.columns:
                df[col] = df[col].fillna(val)
        
        logger.info(f"After filling NaN values: {len(df)} materials")
        
        # 5. Data quality report
        removed = initial_count - len(df)
        removal_rate = (removed / initial_count) * 100 if initial_count > 0 else 0
        logger.info(
            f"Dataset cleaning complete: "
            f"{removed} materials removed ({removal_rate:.1f}%), "
            f"{len(df)} materials retained"
        )
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Fetch Materials Project dataset for ML training"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="Materials Project API key (or set MP_API_KEY env var)"
    )
    parser.add_argument(
        "--num-materials",
        type=int,
        default=5000,
        help="Target number of materials to fetch (default: 5000)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="datasets/materials_large.csv",
        help="Output CSV file path"
    )
    parser.add_argument(
        "--checkpoint",
        type=str,
        default="mp_checkpoint.json",
        help="Checkpoint file for resuming downloads"
    )
    
    args = parser.parse_args()
    
    # Create output directory
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.info("=" * 60)
    logger.info("Materials Project Dataset Fetcher")
    logger.info("=" * 60)
    
    try:
        # Get API key
        api_key = get_mp_api_key(args.api_key)
        logger.info("API key loaded successfully")
        
        # Fetch materials
        fetcher = MaterialsProjectDataFetcher(api_key, args.checkpoint)
        materials = fetcher.fetch_materials(num_materials=args.num_materials)
        
        if not materials:
            logger.error("No materials fetched")
            sys.exit(1)
        
        logger.info(f"Fetched {len(materials)} materials")
        
        # Clean dataset
        df = DatasetCleaner.clean_dataset(materials)
        
        # Save to CSV
        df.to_csv(args.output, index=False)
        logger.info(f"Dataset saved to {args.output}")
        
        # Print summary statistics
        logger.info("=" * 60)
        logger.info("Dataset Summary Statistics")
        logger.info("=" * 60)
        logger.info(f"Total materials: {len(df)}")
        logger.info(f"Unique elements: {df['elements'].nunique()}")
        logger.info(f"Crystal systems: {df['crystal_system'].nunique()}")
        logger.info(f"\nBand gap (eV):")
        logger.info(f"  Mean: {df['band_gap'].mean():.3f}")
        logger.info(f"  Median: {df['band_gap'].median():.3f}")
        logger.info(f"  Std: {df['band_gap'].std():.3f}")
        logger.info(f"  Min: {df['band_gap'].min():.3f}")
        logger.info(f"  Max: {df['band_gap'].max():.3f}")
        
        if "formation_energy_per_atom" in df.columns:
            logger.info(f"\nFormation energy (eV/atom):")
            logger.info(f"  Mean: {df['formation_energy_per_atom'].mean():.3f}")
            logger.info(f"  Median: {df['formation_energy_per_atom'].median():.3f}")
            logger.info(f"  Std: {df['formation_energy_per_atom'].std():.3f}")
        
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
