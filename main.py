"""
Project root entry point that points to app.main:app
Allows running: uvicorn main:app --reload or fastapi dev main.py
"""
from app.main import app

__all__ = ["app"]
