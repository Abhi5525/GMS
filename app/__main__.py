# app/__main__.py - Makes 'python -m app' work
import uvicorn

if __name__ == "__main__":
    print("Starting Vehicle Service API...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )