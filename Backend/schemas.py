from datetime import datetime
from pydantic import BaseModel
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PlateBase(BaseModel):
    plate: str
    make: Optional[str] = None
    colour: Optional[str] = None
    fuel_type: Optional[str] = None
    engine_capacity: Optional[int] = None
    co2_emissions: Optional[int] = None
    tax_status: Optional[str] = None
    tax_due_date: Optional[datetime] = None
    mot_status: Optional[str] = None
    year_of_manufacture: Optional[int] = None
    month_of_first_registration: Optional[str] = None
    euro_status: Optional[str] = None
    marked_for_export: Optional[bool] = False
    first_seen: Optional[datetime] = None
    

class PlateCreate(PlateBase):
    pass 
class Plate(PlateBase):
    id: int

    class Config:
        orm_mode = True



class DetectionBase(BaseModel):
    timestamp: Optional[datetime] = None
    lat: Optional[float] = None
    lng: Optional[float] = None

class DetectionCreate(BaseModel):
    plate: str  
    timestamp: Optional[datetime] = None
    lat: Optional[float] = None
    lng: Optional[float] = None

    class Config:
        orm_mode = True
class Detection(DetectionBase):
    id: int
    plate: str

    class Config:
        orm_mode = True

class PlateInfo(BaseModel):
    make: Optional[str] = None
    colour: Optional[str] = None
    fuel_type: Optional[str] = None
    engine_capacity: Optional[int] = None
    co2_emissions: Optional[int] = None
    tax_status: Optional[str] = None
    mot_status: Optional[str] = None
    year_of_manufacture: Optional[int] = None
    euro_status: Optional[str] = None
    marked_for_export: Optional[bool] = None

    class Config:
        orm_mode = True

class DetectionWithPlate(BaseModel):
    id: int
    plate: str
    timestamp: Optional[datetime] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    plate_info: Optional[PlateInfo] = None

    class Config:
        orm_mode = True