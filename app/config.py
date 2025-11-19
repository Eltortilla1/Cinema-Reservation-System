"""
Application configuration settings
Loads environment variables and provides app-wide configuration
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    database_url: str
    
    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Admin defaults
    default_admin_email: str = "admin@cinema.com"
    default_admin_password: str = "admin123"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
