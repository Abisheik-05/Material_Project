from fastapi import APIRouter, HTTPException, Depends
from backend.models.material_model import MaterialComposition, PropertyPrediction, MaterialRequest, GeneratedMaterial, MaterialGenerateResponse
from backend.services.property_predictor import PropertyPredictor
from backend.services.material_generator import MaterialGenerator
from backend.utils.auth import get_current_user
import random
from typing import List, Dict

router = APIRouter(tags=["materials"])
predictor = PropertyPredictor()
generator = MaterialGenerator()


def _mock_structure(composition: str) -> Dict[str, List[Dict[str, float]]]:
    random.seed(composition)
    atoms: List[Dict[str, float]] = []
    for idx in range(6):
        atoms.append(
            {
                "element": composition[:2].strip() or "X",
                "x": round(random.uniform(-1.5, 1.5), 3),
                "y": round(random.uniform(-1.5, 1.5), 3),
                "z": round(random.uniform(-1.5, 1.5), 3),
            }
        )
    return {"atoms": atoms}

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

@router.get("/material-structure/{composition}")
async def get_material_structure(composition: str):
    """Placeholder endpoint returning mock atomic coordinates."""
    return _mock_structure(composition)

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
