"""
Authentication service
Handles user registration, login, and authentication logic
"""
from datetime import timedelta
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.user import UserCreate, Token
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.exceptions import InvalidCredentialsException
from app.config import settings


def register_user(db: Session, user_data: UserCreate) -> User:
    """
    Register a new user
    
    Args:
        db: Database session
        user_data: User registration data
    
    Returns:
        Created user object
    """
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    db_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        role=UserRole.USER
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """
    Authenticate user with email and password
    
    Args:
        db: Database session
        email: User email
        password: Plain password
    
    Returns:
        Authenticated user object
    
    Raises:
        InvalidCredentialsException: If credentials are invalid
    """
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not verify_password(password, user.password_hash):
        raise InvalidCredentialsException()
    
    return user


def create_user_token(user: User) -> Token:
    """
    Create JWT token for user
    
    Args:
        user: User object
    
    Returns:
        Token object with access token
    """
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role.value},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")
