# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create app instance
app = FastAPI(
    title="Vehicle Service Management API",
    description="AI-assisted vehicle service history system with voice input",
    version="1.0.0",
    docs_url="/docs",  # Enable Swagger UI
    redoc_url="/redoc",  # Enable ReDoc
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
from app.routers import vehicles, services, voice, auth

# app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(vehicles.router, prefix="/api/vehicles", tags=["vehicles"])
# app.include_router(services.router, prefix="/api/services", tags=["Services"])
# app.include_router(voice.router, prefix="/api/voice", tags=["Voice Processing"])

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - Welcome message"""
    return {
        "message": "Vehicle Service Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "vehicle-service-api",
        "timestamp": "2024-01-01T00:00:00Z"  # In real app, use datetime.now()
    }