"""
FastAPI Application Entry & Lifespan Setup
==========================================
Initializes the central FastAPI instance, runs startup lifecycle routines,
and mounts modular routers under the API version prefix (/api/v1).
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.core.database import create_db_and_tables
from app.routers import auth, categories, items

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application Lifespan Events:
    - Code before 'yield' runs on server startup (creates DB tables if missing).
    - Code after 'yield' runs on server shutdown (e.g., closing connection pools).
    """
    create_db_and_tables()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="A modular FastAPI starter backend with JWT Auth and SQLModel relationships",
    version=settings.VERSION,
    lifespan=lifespan
)

# Root health check endpoint (Public)
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "healthy",
        "docs_url": "/docs",
        "api_v1": settings.API_V1_STR
    }

# Register modular routers under /api/v1
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(categories.router, prefix=settings.API_V1_STR)
app.include_router(items.router, prefix=settings.API_V1_STR)
