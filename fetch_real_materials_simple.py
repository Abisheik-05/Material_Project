#!/usr/bin/env python3
"""
Simple, direct Materials Project API fetcher - optimized for real execution.

No complex async/checkpoint - just fetch data reliably.
"""

import sys
import logging
from pathlib import Path
import pandas as pd
from mp_api.client import MPRester

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def fetch_real_materials(api_key: str, target_count: int = 3000, output_file: str = "datasets/materials_real.csv"):
    """
    Fetch real materials from Materials Project API.
    
    Args:
        api_key: Materials Project API key
        target_count: Number of materials to fetch
        output_file: Output CSV file path
    """
    logger.info(f"Starting fetch of {target_count} materials from Materials Project")
    
    materials = []
    material_ids_seen = set()
    
    try:
        with MPRester(api_key) as mpr:
            logger.info("Connected to Materials Project API")
            
            # Search - no parameters returns all materials with pagination support
            search_results = mpr.materials.summary.search()
            
            logger.info("Starting to iterate through materials...")
            
            for i, doc in enumerate(search_results):
                if i >= target_count:
                    logger.info(f"Reached target count of {target_count}")
                    break
                
                # Skip duplicates
                mat_id = str(doc.material_id)
                if mat_id in material_ids_seen:
                    logger.debug(f"Skipping duplicate: {mat_id}")
                    continue
                
                material_ids_seen.add(mat_id)
                
                # Extract relevant fields
                try:
                    material = {
                        "material_id": mat_id,
                        "formula_pretty": doc.formula_pretty if hasattr(doc, "formula_pretty") else None,
                        "band_gap": float(doc.band_gap) if hasattr(doc, "band_gap") and doc.band_gap is not None else None,
                        "formation_energy_per_atom": (
                            float(doc.formation_energy_per_atom) 
                            if hasattr(doc, "formation_energy_per_atom") and doc.formation_energy_per_atom is not None 
                            else None
                        ),
                        "density": float(doc.density) if hasattr(doc, "density") and doc.density is not None else None,
                        "energy_above_hull": (
                            float(doc.energy_above_hull) 
                            if hasattr(doc, "energy_above_hull") and doc.energy_above_hull is not None 
                            else None
                        ),
                        "volume": float(doc.volume) if hasattr(doc, "volume") and doc.volume is not None else None,
                        "nsites": int(doc.nsites) if hasattr(doc, "nsites") and doc.nsites is not None else None,
                        "nelements": int(doc.nelements) if hasattr(doc, "nelements") and doc.nelements is not None else None,
                        "elements": ",".join(sorted([str(e) for e in doc.elements])) if hasattr(doc, "elements") and doc.elements else None,
                        "is_metal": bool(doc.is_metal) if hasattr(doc, "is_metal") else None,
                        "is_magnetic": bool(doc.is_magnetic) if hasattr(doc, "is_magnetic") else None,
                    }
                    
                    # Only include if has required fields
                    if material["material_id"] and material["formula_pretty"]:
                        materials.append(material)
                        
                        if len(materials) % 100 == 0:
                            logger.info(f"Progress: {len(materials)}/{target_count} materials fetched")
                
                except Exception as e:
                    logger.warning(f"Error extracting material {mat_id}: {e}")
                    continue
            
            logger.info(f"Fetching complete: {len(materials)} materials")
    
    except Exception as e:
        logger.error(f"API Error: {e}")
        raise
    
    # Save to CSV
    if materials:
        df = pd.DataFrame(materials)
        df.to_csv(output_file, index=False)
        logger.info(f"[SAVED] Dataset: {output_file}")
        logger.info(f"  Rows: {len(df)}")
        logger.info(f"  Columns: {len(df.columns)}")
        logger.info(f"  File size: {Path(output_file).stat().st_size / 1024 / 1024:.2f} MB")
        logger.info(f"  Columns: {list(df.columns)}")
        return df
    else:
        logger.error("No materials fetched!")
        return None


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Fetch real materials from Materials Project")
    parser.add_argument("--api-key", required=True, help="Materials Project API key")
    parser.add_argument("--num-materials", type=int, default=3000, help="Number of materials to fetch")
    parser.add_argument("--output", default="datasets/materials_real.csv", help="Output CSV file")
    
    args = parser.parse_args()
    
    fetch_real_materials(
        api_key=args.api_key,
        target_count=args.num_materials,
        output_file=args.output
    )
