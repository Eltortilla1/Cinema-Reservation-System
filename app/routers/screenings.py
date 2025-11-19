"""
Screening router
Handles screening-related endpoints
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.screening import ScreeningCreate, ScreeningResponse, ScreeningDetailResponse, SeatResponse
from app.services.screening_service import (
    get_screenings,
    get_screening_by_id,
    create_screening,
    get_screening_seats,
    count_available_seats
)
from app.utils.security import require_admin
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/api/screenings", tags=["Screenings"])


@router.get("/", response_model=List[ScreeningDetailResponse])
def list_screenings(
    movie_id: Optional[int] = Query(None, description="Filter by movie ID"),
    start_date: Optional[datetime] = Query(None, description="Filter screenings after this date"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of screenings with optional filters (public endpoint)
    
    Args:
        movie_id: Optional movie ID filter
        start_date: Optional date filter
        skip: Pagination offset
        limit: Pagination limit
        db: Database session
    
    Returns:
        List of screenings with details
    """
    screenings = get_screenings(db, movie_id, start_date, skip, limit)
    
    # Build detailed response
    response = []
    for screening in screenings:
        available_seats = count_available_seats(db, screening.id)
        response.append(
            ScreeningDetailResponse(
                id=screening.id,
                movie_id=screening.movie_id,
                room_id=screening.room_id,
                start_time=screening.start_time,
                price=screening.price,
                movie_title=screening.movie.title,
                room_name=screening.room.name,
                available_seats=available_seats
            )
        )
    
    return response


@router.get("/{screening_id}/seats", response_model=List[SeatResponse])
def get_seats(screening_id: int, db: Session = Depends(get_db)):
    """
    Get all seats for a screening with availability status (public endpoint)
    
    Args:
        screening_id: Screening ID
        db: Database session
    
    Returns:
        List of seats with availability
    
    Raises:
        HTTPException: If screening not found
    """
    try:
        seats = get_screening_seats(db, screening_id)
        return seats
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/", response_model=ScreeningResponse, status_code=201)
def create_new_screening(
    screening_data: ScreeningCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Create a new screening (admin only)
    
    Args:
        screening_data: Screening creation data
        db: Database session
    
    Returns:
        Created screening
    """
    screening = create_screening(db, screening_data)
    return screening
