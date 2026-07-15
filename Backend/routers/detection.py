from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
import models, schemas
from database import get_db
from sqlalchemy.orm import joinedload

router = APIRouter(prefix="/detection", tags=["plate detection"])

@router.get("/detections", response_model=list[schemas.DetectionWithPlate])
def get_all_detections(db: Session = Depends(get_db)):
    detections = db.query(models.Detection).all()
    results = []
    for d in detections:
        plate_info = db.query(models.Plate).filter(models.Plate.plate == d.plate).first()
        results.append({
            "id": d.id,
            "plate": d.plate,
            "timestamp": d.timestamp,
            "lat": d.lat,
            "lng": d.lng,
            "plate_info": plate_info
        })
    return results
@router.post("/detections", response_model=schemas.DetectionCreate)
def create_detection(detection: schemas.DetectionCreate, db: Session = Depends(get_db)):

    db_detection = models.Detection(
        plate=detection.plate,
        timestamp=detection.timestamp,
        lat=detection.lat,
        lng=detection.lng
    )
    db.add(db_detection)
    db.commit()
    db.refresh(db_detection)
    return db_detection

@router.post("/plate", response_model=schemas.PlateCreate)
def create_plate(plate: schemas.PlateCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Plate).filter(models.Plate.plate == plate.plate).first()
    if existing:
        return existing  # already have it, just return it
    
    db_plate = models.Plate(
            plate = plate.plate,
            make = plate.make,
            colour = plate.colour,
            fuel_type = plate.fuel_type,
            engine_capacity = plate.engine_capacity,
            co2_emissions = plate.co2_emissions,
            tax_status = plate.tax_status,
            tax_due_date = plate.tax_due_date,
            mot_status = plate.mot_status,
            year_of_manufacture = plate.year_of_manufacture,
            month_of_first_registration = plate.month_of_first_registration,
            euro_status = plate.euro_status,
            marked_for_export = plate.marked_for_export,
            first_seen = plate.first_seen
    )
    db.add(db_plate)
    db.commit()
    db.refresh(db_plate)
    return db_plate

@router.get("/plates/{plate}", response_model=schemas.Plate)
def get_plate(plate: str, db: Session = Depends(get_db)):
    db_plate = db.query(models.Plate).filter(models.Plate.plate == plate).first()
    if db_plate is None:
        return {"error": "Plate not found"}
    return db_plate


@router.get("/detections/{plate}", response_model=schemas.Detection)
def get_detections(plate: str, db: Session = Depends(get_db)):      
    db_detections = db.query(models.Detection).join(models.Plate).filter(models.Plate.plate == plate).all()
    if not db_detections:
        return {"error": "No detections found for this plate"}
    return db_detections    

@router.get("/plates", response_model=list[schemas.Plate])
def get_all_plates(db: Session = Depends(get_db)):
    return db.query(models.Plate).all()     

@router.get("/detections", response_model=list[schemas.Detection])
def get_all_detections(db: Session = Depends(get_db)):
    return db.query(models.Detection).all()    
@router.get("/detections/hour", response_model=list[schemas.Detection])
def get_all_detections_by_hour(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date() - func.interval(1, "hour")).all()    
@router.get("/detections/day", response_model=list[schemas.Detection])
def get_all_detections_by_day(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date()).all()    
@router.get("/detections/week", response_model=list[schemas.Detection])
def get_all_detections_by_week(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date() - func.interval(7, "day")).all()    
@router.get("/detections/month", response_model=list[schemas.Detection])
def get_all_detections_by_month(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date() - func.interval(30, "day")).all()    
@router.get("/detections/three", response_model=list[schemas.Detection])
def get_all_detections_by_three_months(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date() - func.interval(90, "day")).all()    
@router.get("/detections/year", response_model=list[schemas.Detection])
def get_all_detections_by_year(db: Session = Depends(get_db)):
    return db.query(models.Detection).filter(models.Detection.timestamp >= func.current_date() - func.interval(365, "day")).all()    

@router.get("/detections/repeat", response_model=list[schemas.Detection])
def get_all_detections_by_repeat(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Detection.plate_id,
        func.count(models.Detection.id).label("count")
    ).group_by(models.Detection.plate_id).having(func.count(models.Detection.id) > 1).subquery()

    return db.query(models.Detection).join(
        subquery,
        models.Detection.plate_id == subquery.c.plate_id
    ).all()
@router.get("/plates/mostPopular", response_model=list[schemas.Plate])
def get_most_popular_plate(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Plate.plate,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.plate).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_plate = db.query(models.Plate).join(
        subquery,
        models.Plate.plate == subquery.c.plate
    ).all()

    return most_popular_plate

@router.get("/plates/mostRecent", response_model=list[schemas.Detection])
def get_most_recent_detections(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Detection.plate_id,
        func.max(models.Detection.timestamp).label("max_timestamp")
    ).group_by(models.Detection.plate_id).subquery()

    recent_detections = db.query(models.Detection).join(
        subquery,
        (models.Detection.plate_id == subquery.c.plate_id) &
        (models.Detection.timestamp == subquery.c.max_timestamp)
    ).all()
    return recent_detections

@router.get("/plates/{make}", response_model=list[schemas.Plate])
def get_plates_by_make(make: str, db: Session = Depends(get_db)):
    return db.query(models.Plate).filter(models.Plate.make == make).all()
@router.get("/plates/{year}", response_model=list[schemas.Plate])
def get_plates_by_year(year: int, db: Session = Depends(get_db)):
    return db.query(models.Plate).filter(models.Plate.year_of_manufacture == year).all()
@router.get("/plates/{fuel_type}", response_model=list[schemas.Plate])
def get_plates_by_fuel_type(fuel_type: str, db: Session = Depends(get_db)):
    return db.query(models.Plate).filter(models.Plate.fuel_type == fuel_type).all()
@router.get("/plates/{colour}", response_model=list[schemas.Plate])
def get_plates_by_colour(colour: str, db: Session = Depends(get_db)):
    return db.query(models.Plate).filter(models.Plate.colour == colour).all()

@router.get("/plates/mostPopular/Make", response_model=list[schemas.Plate])
def get_most_popular_make(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Plate.make,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.make).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_make = db.query(models.Plate).join(
        subquery,
        models.Plate.make == subquery.c.make
    ).all()

    return most_popular_make
@router.get("/plates/mostPopular/Colour", response_model=list[schemas.Plate])
def get_most_popular_colour(db: Session = Depends(get_db)): 
    subquery = db.query(
        models.Plate.colour,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.colour).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_colour = db.query(models.Plate).join(
        subquery,
        models.Plate.colour == subquery.c.colour
    ).all()

    return most_popular_colour
@router.get("/plates/mostPopular/FuelType", response_model=list[schemas.Plate])
def get_most_popular_fuel_type(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Plate.fuel_type,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.fuel_type).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_fuel_type = db.query(models.Plate).join(
        subquery,
        models.Plate.fuel_type == subquery.c.fuel_type
    ).all()

    return most_popular_fuel_type

@router.get("/plates/mostPopular/YearOfManufacture", response_model=list[schemas.Plate])
def get_most_popular_year_of_manufacture(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Plate.year_of_manufacture,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.year_of_manufacture).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_year_of_manufacture = db.query(models.Plate).join(
        subquery,
        models.Plate.year_of_manufacture == subquery.c.year_of_manufacture
    ).all() 

    return most_popular_year_of_manufacture

@router.get("/plates/mostPopular/engine_capacity", response_model=list[schemas.Plate])
def get_most_popular_engine_capacity(db: Session = Depends(get_db)):
    subquery = db.query(
        models.Plate.engine_capacity,
        func.count(models.Plate.id).label("count")
    ).group_by(models.Plate.engine_capacity).order_by(func.count(models.Plate.id).desc()).limit(1).subquery()

    most_popular_engine_capacity = db.query(models.Plate).join(
        subquery,
        models.Plate.engine_capacity == subquery.c.engine_capacity
    ).all()

    return most_popular_engine_capacity
