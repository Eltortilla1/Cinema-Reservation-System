"""
Screening schemas for request/response validation
"""
from pydantic import BaseModel
from datetime import datetime
from typing import List
from decimal import Decimal


class SeatResponse(BaseModel):
    """Schema for seat response"""
    id: int
    row: str
    number: int
    is_available: bool = True
    
    class Config:
        from_attributes = True


class ScreeningBase(BaseModel):
    """Base screening schema"""
    movie_id: int
    room_id: int
    start_time: datetime
    price: Decimal


class ScreeningCreate(ScreeningBase):
    """Schema for screening creation"""
    pass


class ScreeningResponse(ScreeningBase):
    """Schema for screening response"""
    id: int
    
    class Config:
        from_attributes = True


class ScreeningDetailResponse(ScreeningResponse):
    """Schema for detailed screening response with movie info"""
    movie_title: str
    room_name: str
    available_seats: int
