# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from . import models
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get DATABASE_URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL")

# If no DATABASE_URL in .env, use your local PostgreSQL
if not DATABASE_URL:
    # Update this with your ACTUAL PostgreSQL credentials
    # Format: postgresql://username:password@localhost/database_name
    DATABASE_URL = "postgresql://postgres:root123@localhost/GMS_Database"
    print(f"⚠️  Using default DATABASE_URL: {DATABASE_URL}")
    print("💡 Tip: Create a .env file with DATABASE_URL for better security")

print(f"🔗 Connecting to: {DATABASE_URL}")

# Create engine based on database type
if DATABASE_URL.startswith("sqlite"):
    # SQLite needs special connection args
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
else:
    # PostgreSQL, MySQL, etc.
    engine = create_engine(DATABASE_URL)

# Create all tables
try:
    models.Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
except Exception as e:
    print(f"❌ Error creating tables: {e}")
    print("Possible issues:")
    print("1. PostgreSQL not running")
    print("2. Wrong username/password")
    print("3. Database doesn't exist")
    print("4. Network/firewall issue")

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency to get database session
    FastAPI will use this in endpoints
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()