from datetime import datetime, timezone
from typing import Any

from backend.database import materials_history_collection


class StorageService:
    def __init__(self):
        self.collection = materials_history_collection

    def save_materials(
        self,
        user_email: str,
        input_data: dict[str, float],
        results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        if self.collection is None:
            raise RuntimeError("MongoDB connection is not available.")

        document = {
            "user_email": user_email,
            "input_parameters": {
                "bandgap": float(input_data["bandgap"]),
                "stability": float(input_data["stability"]),
                "conductivity": float(input_data["conductivity"]),
            },
            "generated_materials": [
                {
                    "composition": material["composition"],
                    "bandgap": float(material["bandgap"]),
                    "stability": float(material["stability"]),
                    "conductivity": float(material["conductivity"]),
                    "score": float(
                        material.get("score", material.get("match_score", 0.0))
                    ),
                }
                for material in results
            ],
            "created_at": datetime.now(timezone.utc),
        }

        inserted = self.collection.insert_one(document)
        document["_id"] = str(inserted.inserted_id)
        document["created_at"] = document["created_at"].isoformat()
        return document

    def get_user_history(self, user_email: str) -> list[dict[str, Any]]:
        if self.collection is None:
            raise RuntimeError("MongoDB connection is not available.")

        history = self.collection.find(
            {"user_email": user_email},
            sort=[("created_at", -1)],
        )

        records: list[dict[str, Any]] = []
        for item in history:
            records.append(
                {
                    "_id": str(item["_id"]),
                    "user_email": item["user_email"],
                    "input_parameters": item["input_parameters"],
                    "generated_materials": item["generated_materials"],
                    "created_at": item["created_at"].isoformat()
                    if hasattr(item["created_at"], "isoformat")
                    else str(item["created_at"]),
                }
            )

        return records
