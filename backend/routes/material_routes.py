from fastapi import APIRouter, HTTPException, Depends
from backend.models.material_model import MaterialComposition, PropertyPrediction, MaterialRequest, GeneratedMaterial, MaterialGenerateResponse
from backend.services.property_predictor import PropertyPredictor
from backend.services.material_generator import MaterialGenerator
from backend.services.storage_service import StorageService
from backend.utils.auth import get_current_user
from typing import List

router = APIRouter(tags=["materials"])
predictor = PropertyPredictor()
generator = MaterialGenerator()
storage = StorageService()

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
        
        # Save generation to history
        storage.save_generation(constraints, results)
        
        return MaterialGenerateResponse(materials=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
