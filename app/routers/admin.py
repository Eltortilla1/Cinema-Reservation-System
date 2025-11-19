"""
Admin router
Handles administrative endpoints
"""
from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserResponse
from app.schemas.reservation import ReservationDetailResponse
from app.services.admin_service import (
    get_all_reservations,
    promote_user_to_admin,
    get_system_stats,
    get_screening_stats
)
from app.utils.security import require_admin
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/reservations", response_model=List[ReservationDetailResponse])
def list_all_reservations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Get all reservations in the system (admin only)
    
    Args:
        skip: Pagination offset
        limit: Pagination limit
        db: Database session
    
    Returns:
        List of all reservations with details
    """
    reservations = get_all_reservations(db, skip, limit)
    
    # Build detailed response
    response = []
    for reservation in reservations:
        seats = [f"{rs.seat.row}{rs.seat.number}" for rs in reservation.reservation_seats]
        response.append(
            ReservationDetailResponse(
                id=reservation.id,
                screening_id=reservation.screening_id,
                status=reservation.status.value,
                created_at=reservation.created_at,
                seat_count=len(seats),
                movie_title=reservation.screening.movie.title,
                screening_time=reservation.screening.start_time,
                room_name=reservation.screening.room.name,
                seats=seats
            )
        )
    
    return response


@router.post("/users/{user_id}/promote", response_model=UserResponse)
def promote_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Promote a user to admin role (admin only)
    
    Args:
        user_id: User ID to promote
        db: Database session
    
    Returns:
        Updated user
    
    Raises:
        HTTPException: If user not found
    """
    try:
        user = promote_user_to_admin(db, user_id)
        return user
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.get("/stats", response_model=Dict)
def get_stats(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Get system statistics (admin only)
    
    Args:
        db: Database session
    
    Returns:
        Dictionary with system statistics
    """
    stats = get_system_stats(db)
    return stats


@router.get("/screenings/{screening_id}/stats", response_model=Dict)
def get_screening_statistics(
    screening_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Get statistics for a specific screening (admin only)
    
    Args:
        screening_id: Screening ID
        db: Database session
    
    Returns:
        Dictionary with screening statistics
    
    Raises:
        HTTPException: If screening not found
    """
    try:
        stats = get_screening_stats(db, screening_id)
        return stats
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
