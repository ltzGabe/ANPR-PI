from sqlalchemy import Column, ForeignKey, Integer, String
from database import Base
from datetime import datetime
from sqlalchemy import Float, DateTime, Boolean, Date
from sqlalchemy.orm import relationship


class Detection(Base):
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True)
    plate = Column(String(10), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    lat = Column(Float)
    lng = Column(Float)

class Plate(Base):
    __tablename__ = "plates"

    id = Column(Integer, primary_key=True, index=True)
    plate = Column(String(10), unique=True, index=True, nullable=False)
    make = Column(String)
    colour = Column(String)
    fuel_type = Column(String)
    engine_capacity = Column(Integer)
    co2_emissions = Column(Integer)
    tax_status = Column(String)
    tax_due_date = Column(Date)
    mot_status = Column(String)
    year_of_manufacture = Column(Integer)
    month_of_first_registration = Column(String)
    euro_status = Column(String)
    first_seen = Column(DateTime, nullable=True) 
    marked_for_export = Column(Boolean)