"""
Authentication Router
=====================
Handles user registration, login (JWT token generation), and the /me endpoint.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.core.database import get_session
from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.models import Token, User, UserCreate, UserResponse

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account"
)
def register(
    payload: UserCreate,
    session: Session = Depends(get_session)
):
    """
    Registers a new user:
    1. Verifies that the email is not already taken.
    2. Hashes the password with bcrypt.
    3. Saves user into the database and returns the UserResponse (without password hash).
    """
    existing_user = session.exec(select(User).where(User.email == payload.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists."
        )

    # Hash the password with bcrypt before saving to DB
    hashed_pwd = hash_password(payload.password)
    user = User(
        email=payload.email,
        hashed_password=hashed_pwd
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@router.post(
    "/login",
    response_model=Token,
    summary="Log in using OAuth2 password flow and get a JWT access token"
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """
    Standard OAuth2 password login:
    - OAuth2 requires form fields named 'username' and 'password'.
    - 'username' is used as the user's email.
    - If valid, returns a signed JWT access_token.
    """
    user = session.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )

    # Generate JWT token signed with server's secret key
    access_token = create_access_token(subject=user.id)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get details of currently authenticated user"
)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    """
    Protected endpoint:
    Uses Depends(get_current_user) to verify the Bearer token in the request header
    and returns the authenticated user's profile.
    """
    return current_user
