import json
import os
from datetime import datetime
from typing import List, Dict
from backend.models.material_model import GeneratedMaterial

class StorageService:
    def __init__(self, file_path="backend/data/generation_history.json"):
        # Resolve to an absolute path for reliability
        self.file_path = os.path.abspath(os.path.join(os.getcwd(), file_path))
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def save_generation(self, constraints: Dict, materials: List[GeneratedMaterial]):
        try:
            record = {
                "timestamp": datetime.now().isoformat(),
                "constraints": constraints,
                "top_ranked_result": materials[0].dict() if materials else None,
                "generated_materials": [m.dict() for m in materials]
            }
            
            with open(self.file_path, 'r') as f:
                data = json.load(f)
                
            data.append(record)
            
            with open(self.file_path, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Failed to save generation history: {e}")
