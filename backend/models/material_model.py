from pydantic import BaseModel
from typing import Dict, List, Optional

class MaterialComposition(BaseModel):
    composition: str  # e.g., "Fe2O3"

class PropertyPrediction(BaseModel):
    composition: str
    properties: Dict[str, float]

class MaterialRequest(BaseModel):
    bandgap: float
    stability: float
    conductivity: float

class GeneratedMaterial(BaseModel):
    composition: str
    bandgap: float
    stability: float
    conductivity: float
    match_score: float
    novelty: float

class MaterialGenerateResponse(BaseModel):
    materials: List[GeneratedMaterial]
