from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr

from backend.services.storage_service import StorageService
from backend.utils.auth import get_current_user


class InputParameters(BaseModel):
    bandgap: float
    stability: float
    conductivity: float


class StoredMaterial(BaseModel):
    composition: str
    bandgap: float
    stability: float
    conductivity: float
    score: float


class SaveResultsRequest(BaseModel):
    user_email: EmailStr
    input_parameters: InputParameters
    generated_materials: List[StoredMaterial]


class HistoryItem(BaseModel):
    _id: str
    user_email: EmailStr
    input_parameters: InputParameters
    generated_materials: List[StoredMaterial]
    created_at: str


router = APIRouter(tags=["storage"])
storage_service = StorageService()


@router.post("/save-results")
def save_results(
    payload: SaveResultsRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        if payload.user_email != current_user["email"]:
            raise HTTPException(status_code=403, detail="You can only save your own results.")

        saved_record = storage_service.save_materials(
            user_email=payload.user_email,
            input_data=payload.input_parameters.model_dump(),
            results=[material.model_dump() for material in payload.generated_materials],
        )
        return {
            "message": "Results saved successfully",
            "data": saved_record,
        }
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/history/{email}")
def get_history(
    email: EmailStr,
    current_user: dict = Depends(get_current_user),
):
    try:
        if str(email) != current_user["email"]:
            raise HTTPException(status_code=403, detail="You can only view your own history.")

        history = storage_service.get_user_history(str(email))
        return {"history": history}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
