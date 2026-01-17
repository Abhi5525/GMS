# app/routers/vehicles.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app import models, schemas
from app.dependencies import get_db


router = APIRouter(tags=["vehicles"])

@router.post("/", response_model=schemas.VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    vehicle: schemas.VehicleCreate, 
    db: Session = Depends(get_db)
):
    """
    Create a new vehicle with owner (customer)
    """
    # Check if vehicle already exists
    db_vehicle = db.query(models.Vehicle).filter(
        models.Vehicle.registration_number == vehicle.registration_number
    ).first()
    
    if db_vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle with this registration number already exists"
        )
    
    # Find or create customer by phone
    customer = db.query(models.Customer).filter(
        models.Customer.phone == vehicle.owner_phone
    ).first()
    
    if not customer:
        # Create new customer
        customer = models.Customer(
            name="Unknown",  # We don't have name, only phone
            phone=vehicle.owner_phone
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)
    
    # Create vehicle
    db_vehicle = models.Vehicle(
        registration_number=vehicle.registration_number,
        make=vehicle.make,
        model=vehicle.model,
        year=vehicle.year,
        vehicle_type=vehicle.vehicle_type,
        color=vehicle.color,
        owner_id=customer.id
    )
    
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    
    return db_vehicle

@router.get("/", response_model=List[schemas.VehicleResponse])
def get_vehicles(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all vehicles with pagination
    """
    vehicles = db.query(models.Vehicle).offset(skip).limit(limit).all()
    return vehicles

@router.get("/{registration}", response_model=schemas.VehicleResponse)
def get_vehicle(
    registration: str, 
    db: Session = Depends(get_db)
):
    """
    Get vehicle by registration number
    """
    vehicle = db.query(models.Vehicle).filter(
        models.Vehicle.registration_number == registration
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    return vehicle

@router.get("/{registration}/history", response_model=List[schemas.ServiceRecordResponse])
def get_vehicle_history(
    registration: str,
    status: Optional[schemas.ServiceStatus] = None,
    db: Session = Depends(get_db)
):
    """
    Get service history of a vehicle
    Optional filter by status (draft, approved, etc.)
    """
    # Find vehicle
    vehicle = db.query(models.Vehicle).filter(
        models.Vehicle.registration_number == registration
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Query service records
    query = db.query(models.ServiceRecord).filter(
        models.ServiceRecord.vehicle_id == vehicle.id
    )
    
    # Filter by status if provided
    if status:
        query = query.filter(models.ServiceRecord.status == status)
    
    # Order by service date (newest first)
    query = query.order_by(models.ServiceRecord.service_date.desc())
    
    service_records = query.all()
    return service_records