from fastapi import APIRouter, HTTPException
from backend.models.material_model import MaterialComposition, PropertyPrediction, MaterialRequest, GeneratedMaterial, MaterialGenerateResponse
from backend.services.property_predictor import PropertyPredictor
from backend.services.material_generator import MaterialGenerator
from typing import List

router = APIRouter(tags=["materials"])
predictor = PropertyPredictor()
generator = MaterialGenerator()

@router.post("/predict", response_model=PropertyPrediction)
async def predict_material_properties(request: MaterialComposition):
    try:
        properties = predictor.predict(request.composition)
        return PropertyPrediction(composition=request.composition, properties=properties)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-material", response_model=MaterialGenerateResponse)
async def generate_materials(request: MaterialRequest):
    try:
        results = generator.generate({
            "bandgap": request.bandgap,
            "stability": request.stability,
            "conductivity": request.conductivity
        })
        return MaterialGenerateResponse(materials=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
