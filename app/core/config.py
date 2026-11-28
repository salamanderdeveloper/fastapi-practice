"""
Global Application Configuration
=================================
This file defines application-wide settings using Pydantic Settings.
Settings can be read from environment variables or a .env file automatically.
"""

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API metadata
    PROJECT_NAME: str = "Item Manager API"
    API_V1_STR: str = "/api/v1"  # Base URL prefix for all API endpoints
    VERSION: str = "1.0.0"
    
    # Database connection string (SQLite file in project root; swap for PostgreSQL/Supabase URL in production)
    DATABASE_URL: str = "sqlite:///./items.db"
    
    # JWT (JSON Web Token) Security Settings
    # In production, keep JWT_SECRET_KEY secret and load it from environment variables!
    JWT_SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # Token valid for 24 hours

# Singleton instance used throughout the entire application
settings = Settings()
