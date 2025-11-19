"""
Movie schemas for request/response validation
"""
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class GenreBase(BaseModel):
    """Base genre schema"""
    name: str


class GenreResponse(GenreBase):
    """Schema for genre response"""
    id: int
    
    class Config:
        from_attributes = True


class MovieBase(BaseModel):
    """Base movie schema with common fields"""
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    duration_minutes: int


class MovieCreate(MovieBase):
    """Schema for movie creation"""
    genre_ids: List[int] = []


class MovieUpdate(BaseModel):
    """Schema for movie update (all fields optional)"""
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    duration_minutes: Optional[int] = None
    genre_ids: Optional[List[int]] = None


class MovieResponse(MovieBase):
    """Schema for movie response"""
    id: int
    created_at: datetime
    genres: List[GenreResponse] = []
    
    class Config:
        from_attributes = True
