"""
Authentication router
Handles user registration and login endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.services.auth_service import register_user, authenticate_user, create_user_token
from app.utils.exceptions import InvalidCredentialsException

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user
    
    Args:
        user_data: User registration information
        db: Database session
    
    Returns:
        Created user information
    
    Raises:
        HTTPException: If email already exists
    """
    try:
        user = register_user(db, user_data)
        return user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login user and return JWT token
    
    Args:
        credentials: User login credentials
        db: Database session
    
    Returns:
        JWT access token
    
    Raises:
        HTTPException: If credentials are invalid
    """
    try:
        user = authenticate_user(db, credentials.email, credentials.password)
        token = create_user_token(user)
        return token
    except InvalidCredentialsException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
