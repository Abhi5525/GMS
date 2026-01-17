# app/schemas.py
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# Enums (same as in models.py)
class VehicleType(str, Enum):
    CAR = "car"
    BIKE = "bike"
    SCOOTER = "scooter"
    TRUCK = "truck"
    OTHER = "other"

class ServiceStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"

class ServiceType(str, Enum):
    REGULAR = "regular"
    REPAIR = "repair"
    INSPECTION = "inspection"
    WARRANTY = "warranty"
    OTHER = "other"

class UserRole(str, Enum):
    ADMIN = "admin"
    MECHANIC = "mechanic"
    MANAGER = "manager"

# --- Request Schemas (for POST/PUT) ---

class CustomerCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None

class VehicleCreate(BaseModel):
    registration_number: str
    make: str
    model: str
    year: int
    vehicle_type: VehicleType = VehicleType.CAR
    color: Optional[str] = None
    owner_phone: str  # We'll find/create customer by phone
    
    @field_validator('year')
    def validate_year(cls, v):
        current_year = datetime.now().year
        if v < 1900 or v > current_year + 1:
            raise ValueError(f'Year must be between 1900 and {current_year + 1}')
        return v

class ServiceRecordCreate(BaseModel):
    vehicle_registration: str
    service_date: date = date.today()
    odometer_reading: Optional[int] = None
    service_type: ServiceType = ServiceType.REGULAR
    work_summary: Optional[str] = None
    total_cost: Optional[float] = None
    mechanic_id: Optional[int] = None

class VoiceProcessingRequest(BaseModel):
    vehicle_registration: str
    transcript: str  # Voice transcript text

# --- Response Schemas (for GET) ---

class CustomerResponse(CustomerCreate):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True  # For SQLAlchemy compatibility

class VehicleResponse(BaseModel):
    id: int
    registration_number: str
    make: str
    model: str
    year: int
    vehicle_type: VehicleType
    color: Optional[str]
    owner: CustomerResponse
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ServiceRecordResponse(BaseModel):
    id: int
    vehicle: VehicleResponse
    status: ServiceStatus
    service_type: ServiceType
    service_date: date
    odometer_reading: Optional[int]
    work_summary: Optional[str]
    total_cost: Optional[float]
    voice_transcript: Optional[str]
    processing_confidence: Optional[float]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# --- Authentication Schemas ---

class UserCreate(BaseModel):
    username: str
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    password: str
    role: UserRole = UserRole.MECHANIC

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str