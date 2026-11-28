"""
FastAPI Authentication Dependencies
===================================
Provides reusable dependency functions (used with Depends) across API routers.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session
from app.core.database import get_session
from app.core.security import decode_access_token
from app.schemas.models import User

# OAuth2PasswordBearer instructs FastAPI to extract the token from:
# Header: "Authorization: Bearer <token>"
# tokenUrl tells Swagger UI where to send credentials when clicking the "Authorize" button
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
) -> User:
    """
    Authentication Guard Dependency:
    1. Extracts and decodes the JWT bearer token.
    2. Validates that the token signature is authentic and not expired.
    3. Looks up the User from the database using the token's 'sub' claim.
    4. Raises HTTP 401 Unauthorized if token is invalid or user is not found.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Step 1: Decode JWT
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    # Step 2: Extract user ID
    user_id_str: str = payload.get("sub")
    if user_id_str is None:
        raise credentials_exception
        
    try:
        user_id = int(user_id_str)
    except ValueError:
        raise credentials_exception
        
    # Step 3: Fetch active user from database
    user = session.get(User, user_id)
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
        
    return user
