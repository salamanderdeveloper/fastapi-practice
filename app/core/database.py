"""
Database Connection & Session Management
=========================================
Configures the SQLModel/SQLAlchemy database engine and session generator.
"""

from typing import Generator
from sqlmodel import Session, create_engine, SQLModel
from app.core.config import settings

# For SQLite, check_same_thread=False allows FastAPI worker threads to use the same connection
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

# Central database engine that maintains connection pools
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,  # Set echo=True to see raw SQL queries printed in your console
    connect_args=connect_args
)

def create_db_and_tables():
    """
    Called on FastAPI application startup.
    Scans all SQLModel classes with table=True and creates tables in the DB if they don't exist.
    """
    SQLModel.metadata.create_all(engine)

def get_session() -> Generator[Session, None, None]:
    """
    FastAPI Dependency for database sessions:
    1. Opens a new database session when an HTTP request arrives.
    2. Yields the session to the router function.
    3. Automatically commits/closes the session when the request finishes (preventing connection leaks).
    """
    with Session(engine) as session:
        yield session
