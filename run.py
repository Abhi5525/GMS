# run.py - Run this to start the server
import uvicorn
import sys
import os

def main():
    """Start the FastAPI server"""
    print("=" * 60)
    print("🚀 Vehicle Service Management System")
    print("=" * 60)
    print("\nStarting server...")
    print(f"📡 API URL: http://localhost:8000")
    print(f"📚 Documentation: http://localhost:8000/docs")
    print(f"📖 ReDoc: http://localhost:8000/redoc")
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    # Start server
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()