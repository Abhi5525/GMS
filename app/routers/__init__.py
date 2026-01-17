# app/routers/__init__.py
# This makes routers a Python package
from .vehicles import router as vehicles_router

__all__ = ["vehicles_router"]