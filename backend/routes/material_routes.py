from fastapi import APIRouter, HTTPException, Depends
from backend.models.material_model import MaterialComposition, PropertyPrediction, MaterialRequest, GeneratedMaterial, MaterialGenerateResponse
from backend.services.property_predictor import PropertyPredictor
from backend.services.material_generator import MaterialGenerator
from backend.services.material_structure_service import (
    get_material_structure,
    mock_structure,
    MissingAPIKeyError,
)
from backend.utils.auth import get_current_user
from typing import List, Dict
import math

router = APIRouter(tags=["materials"])
predictor = PropertyPredictor()
generator = MaterialGenerator()


@router.post("/predict", response_model=PropertyPrediction)
async def predict_material_properties(
    request: MaterialComposition,
    current_user: dict = Depends(get_current_user)
):
    try:
        properties = predictor.predict(request.composition)
        return PropertyPrediction(composition=request.composition, properties=properties)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/structural-neighbors/{composition}")
async def structural_neighbors(
    composition: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Return the closest known materials in the bundled dataset using a simple
    property-space similarity metric. Provides a lightweight stand‑in for
    structural matching while we await a full crystallography pipeline.
    """
    # Ensure we have a reference dataset
    if generator.known_materials is None or generator.known_materials.empty:
        raise HTTPException(status_code=503, detail="Structural neighbor dataset unavailable")

    try:
        target_props = predictor.predict(composition)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Unable to predict properties for {composition}: {e}")

    neighbors: List[Dict[str, float]] = []
    for _, row in generator.known_materials.iterrows():
        try:
            # Extract values from new format (with uncertainty)
            bandgap_val = target_props.get("band_gap", {}).get("value", 0) if isinstance(target_props.get("band_gap"), dict) else target_props.get("bandgap", 0)
            stability_val = target_props.get("formation_energy", {}).get("value", 0) if isinstance(target_props.get("formation_energy"), dict) else target_props.get("stability", 0)
            cond_val = target_props.get("density", {}).get("value", 1e-6) if isinstance(target_props.get("density"), dict) else target_props.get("conductivity", 1e-6)
            
            # Distance in normalized property space (bandgap, stability, conductivity)
            dist = math.sqrt(
                ((bandgap_val - float(row.get("band_gap", row.get("bandgap", 0)))) / 10) ** 2 +
                (stability_val - float(row.get("formation_energy", row.get("stability", 0)))) ** 2 +
                (
                    math.log10(max(cond_val, 1e-6)) -
                    math.log10(max(float(row.get("density", row.get("conductivity", 1e-6))), 1e-6))
                ) ** 2 / 25
            )
            similarity = max(0.0, 1.0 - dist)

            neighbors.append({
                "composition": row["composition"],
                "bandgap": float(row.get("band_gap", row.get("bandgap", 0))),
                "stability": float(row.get("formation_energy", row.get("stability", 0))),
                "conductivity": float(row.get("density", row.get("conductivity", 0))),
                "similarity": round(similarity, 3),
                "structure": mock_structure(row["composition"])["atoms"],
            })
        except Exception:
            # Skip malformed rows but keep the endpoint responsive
            continue

    neighbors.sort(key=lambda x: x["similarity"], reverse=True)
    top_neighbors = neighbors[:6]

    return {
        "target": {"composition": composition, **target_props},
        "neighbors": top_neighbors
    }

@router.get("/material-structure/{composition}")
async def material_structure(composition: str):
    """Return atomic structure for a composition via Materials Project, with safe fallbacks."""
    try:
        return get_material_structure(composition)
    except MissingAPIKeyError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        # Gracefully fall back to a deterministic mock structure
        print(f"material-structure fallback for {composition}: {e}")
        return mock_structure(composition)

@router.post("/generate-material", response_model=MaterialGenerateResponse)
async def generate_materials(
    request: MaterialRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        constraints = {
            "bandgap": request.bandgap,
            "stability": request.stability,
            "conductivity": request.conductivity
        }
        results = generator.generate(constraints)

        return MaterialGenerateResponse(materials=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
