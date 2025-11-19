"""
Reservation schemas for request/response validation
"""
from pydantic import BaseModel
from datetime import datetime
from typing import List


class ReservationCreate(BaseModel):
    """Schema for reservation creation"""
    screening_id: int
    seat_ids: List[int]


class ReservationResponse(BaseModel):
    """Schema for reservation response"""
    id: int
    screening_id: int
    status: str
    created_at: datetime
    seat_count: int
    
    class Config:
        from_attributes = True


class ReservationDetailResponse(ReservationResponse):
    """Schema for detailed reservation response"""
    movie_title: str
    screening_time: datetime
    room_name: str
    seats: List[str]  # ["A1", "A2", etc.]
