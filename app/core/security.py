"""
Cryptographic Security & JWT Utilities
======================================
Handles password hashing (bcrypt) and JSON Web Token (JWT) encoding/decoding.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional
import jwt
from passlib.context import CryptContext
from app.core.config import settings

# -----------------------------------------------------------------------------
# 1. Password Hashing (Bcrypt)
# -----------------------------------------------------------------------------
# CryptContext manages password hashing algorithms with automatic salting
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Transforms a plain-text password into an irreversible bcrypt hash.
    Example: "mySecret123" -> "$2b$12$KIXuP8QvX9ZqY0r7K1.2Nu0wA8jE3k5F4G..."
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compares a candidate plain-text password against a stored bcrypt hash.
    Uses constant-time comparison to prevent timing attacks.
    """
    return pwd_context.verify(plain_password, hashed_password)

# -----------------------------------------------------------------------------
# 2. JWT Generation & Verification
# -----------------------------------------------------------------------------
def create_access_token(subject: str | Any, expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a digitally signed JWT token containing the user ID in the 'sub' claim.
    The client sends this token in the 'Authorization: Bearer <token>' header on future requests.
    """
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {
        "sub": str(subject),                    # Subject claim (user's unique ID)
        "exp": expire,                          # Expiration timestamp
        "iat": datetime.now(timezone.utc),      # Issued at timestamp
    }
    # Sign with HMAC-SHA256 using our server's secret key
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """
    Decodes and validates a JWT token.
    Returns the payload dictionary if the signature is valid and token is not expired.
    Returns None if forged, expired, or malformed.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None
