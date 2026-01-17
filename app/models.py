# backend/models.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Date, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
import enum  # Python's enum module
from sqlalchemy import Enum as SQLAEnum  # SQLAlchemy's Enum

Base = declarative_base()

# --- Python Enums (for type hints and validation) ---

class VehicleType(str, enum.Enum):
    CAR = "car"
    BIKE = "bike"
    SCOOTER = "scooter"
    TRUCK = "truck"
    OTHER = "other"

class ServiceStatus(str, enum.Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"

class ServiceType(str, enum.Enum):
    REGULAR = "regular"
    REPAIR = "repair"
    INSPECTION = "inspection"
    WARRANTY = "warranty"
    OTHER = "other"

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MECHANIC = "mechanic"
    MANAGER = "manager"

# --- SQLAlchemy Models (Database Tables) ---

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=True)

    # Use SQLAlchemy Enum with the Python Enum class
    role = Column(SQLAEnum(UserRole), default=UserRole.MECHANIC, nullable=False)

    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    services_created = relationship("ServiceRecord", back_populates="mechanic", 
                                  foreign_keys="[ServiceRecord.mechanic_id]")
    services_approved = relationship("ServiceRecord", back_populates="approver", 
                                    foreign_keys="[ServiceRecord.approved_by]")

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    address = Column(Text, nullable=True)

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    vehicles = relationship("Vehicle", back_populates="owner")

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    registration_number = Column(String, unique=True, index=True, nullable=False)
    make = Column(String, nullable=False)
    model = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    
    # Use SQLAlchemy Enum with the Python Enum class
    vehicle_type = Column(SQLAEnum(VehicleType), default=VehicleType.CAR, nullable=False)
    
    color = Column(String, nullable=True)
    owner_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    owner = relationship("Customer", back_populates="vehicles")
    service_records = relationship("ServiceRecord", back_populates="vehicle", 
                                 cascade="all, delete-orphan")

class ServiceRecord(Base):
    __tablename__ = "service_records"
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    mechanic_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # Status and type - Use SQLAlchemy Enum
    status = Column(SQLAEnum(ServiceStatus), default=ServiceStatus.DRAFT, index=True)
    service_type = Column(SQLAEnum(ServiceType), default=ServiceType.REGULAR)
    
    # Service details
    service_date = Column(Date, default=func.now(), nullable=False)
    odometer_reading = Column(Integer)  # in kilometers
    next_service_date = Column(Date)  # for reminder
    next_service_km = Column(Integer)  # next service at X km
    
    # --- VOICE PROCESSING FIELDS ---
    voice_transcript = Column(Text)  # Raw transcript from speech-to-text
    processing_confidence = Column(Float)  # 0.0 to 1.0
    parsed_data = Column(JSON)  # Store AI-parsed data as JSON
    
    # --- FINAL APPROVED DATA ---
    work_summary = Column(Text)  # Human-readable summary
    detailed_notes = Column(Text)  # Any additional notes
    
    # Cost information
    labor_cost = Column(Float, default=0.0)
    parts_cost = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    payment_status = Column(String(20), default="pending")  # pending, paid, partial
    
    # Approval info
    approved_at = Column(DateTime)
    approved_by = Column(Integer, ForeignKey("users.id"))
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="service_records")
    mechanic = relationship("User", back_populates="services_created", 
                          foreign_keys=[mechanic_id])
    approver = relationship("User", back_populates="services_approved", 
                          foreign_keys=[approved_by])
    service_items = relationship("ServiceItem", back_populates="service_record", 
                               cascade="all, delete-orphan")
    parts_used = relationship("PartUsage", back_populates="service_record", 
                            cascade="all, delete-orphan")

class ServiceItem(Base):
    __tablename__ = "service_items"
    
    id = Column(Integer, primary_key=True, index=True)
    service_record_id = Column(Integer, ForeignKey("service_records.id"), 
                             nullable=False, index=True)
    
    item_name = Column(String(100), nullable=False)
    description = Column(Text)
    labor_time = Column(Float)  # in hours
    labor_rate = Column(Float)  # per hour
    labor_cost = Column(Float)  # labor_time * labor_rate
    
    created_at = Column(DateTime, default=func.now())
    
    service_record = relationship("ServiceRecord", back_populates="service_items")

class PartCatalog(Base):
    __tablename__ = "part_catalog"
    
    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String(50), unique=True, index=True)
    part_name = Column(String(100), nullable=False, index=True)
    description = Column(Text)
    category = Column(String(50))
    brand = Column(String(50))
    
    compatible_vehicles = Column(JSON)
    vehicle_types = Column(JSON)
    
    unit_price = Column(Float, nullable=False)
    average_life_km = Column(Integer)
    warranty_months = Column(Integer, default=12)
    
    in_stock = Column(Boolean, default=True)
    reorder_level = Column(Integer, default=5)
    
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    part_usages = relationship("PartUsage", back_populates="part")

class PartUsage(Base):
    __tablename__ = "part_usages"
    
    id = Column(Integer, primary_key=True, index=True)
    service_record_id = Column(Integer, ForeignKey("service_records.id"), 
                             nullable=False, index=True)
    part_id = Column(Integer, ForeignKey("part_catalog.id"), 
                   nullable=False, index=True)
    
    quantity = Column(Integer, default=1, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    
    warranty_applied = Column(Boolean, default=True)
    warranty_months = Column(Integer)
    warranty_start_date = Column(Date)
    
    installed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    installation_notes = Column(Text)
    
    created_at = Column(DateTime, default=func.now())
    
    service_record = relationship("ServiceRecord", back_populates="parts_used")
    part = relationship("PartCatalog", back_populates="part_usages")
    installer = relationship("User", foreign_keys=[installed_by])

class VoiceProcessingLog(Base):
    __tablename__ = "voice_processing_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    audio_duration = Column(Float)
    transcript = Column(Text)
    original_text = Column(Text)
    
    parsed_data = Column(JSON)
    confidence_score = Column(Float)
    processing_time_ms = Column(Integer)
    
    error_message = Column(Text)
    success = Column(Boolean, default=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    vehicle_registration = Column(String(20))
    browser_info = Column(String(200))
    
    created_at = Column(DateTime, default=func.now())
    
    user = relationship("User", foreign_keys=[user_id])

class WarrantyAlert(Base):
    __tablename__ = "warranty_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    part_usage_id = Column(Integer, ForeignKey("part_usages.id"), 
                         nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), 
                      nullable=False, index=True)
    
    warranty_end_date = Column(Date, nullable=False)
    alert_sent = Column(Boolean, default=False)
    alert_sent_date = Column(DateTime)
    
    needs_attention = Column(Boolean, default=False)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    part_usage = relationship("PartUsage", foreign_keys=[part_usage_id])
    vehicle = relationship("Vehicle", foreign_keys=[vehicle_id])