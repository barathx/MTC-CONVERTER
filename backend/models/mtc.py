from pydantic import BaseModel
from typing import Dict, List, Optional

class ChemicalComposition(BaseModel):
    carbon: Optional[float] = None
    manganese: Optional[float] = None
    silicon: Optional[float] = None
    phosphorus: Optional[float] = None
    sulfur: Optional[float] = None
    chromium: Optional[float] = None
    nickel: Optional[float] = None
    molybdenum: Optional[float] = None

class MechanicalProperties(BaseModel):
    tensile_strength: Optional[float] = None
    yield_strength: Optional[float] = None
    elongation: Optional[float] = None

class MTCData(BaseModel):
    material_grade: str
    heat_number: str
    chemical_composition: ChemicalComposition
    mechanical_properties: MechanicalProperties
    verification_status: str = "PENDING"
    verification_details: List[str] = []
