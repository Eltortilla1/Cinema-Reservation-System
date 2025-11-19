"""
Reservation router
Handles reservation creation, viewing, and cancellation
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.reservation import ReservationCreate, ReservationResponse, ReservationDetailResponse
from app.services.reservation_service import (
    create_reservation,
    get_user_reservations,
    get_reservation_by_id,
    cancel_reservation
)
from app.models.user import User
from app.utils.security import get_current_user
from app.utils.exceptions import NotFoundException, SeatAlreadyReservedException, CinemaException

router = APIRouter(prefix="/api/reservations", tags=["Reservations"])


@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
def create_new_reservation(
    reservation_data: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new reservation
    
    Args:
        reservation_data: Reservation data including seat IDs
        db: Database session
        current_user: Authenticated user
    
    Returns:
        Created reservation
    
    Raises:
        HTTPException: If validation fails or seats are unavailable
    """
    try:
        reservation = create_reservation(db, current_user, reservation_data)
        return ReservationResponse(
            id=reservation.id,
            screening_id=reservation.screening_id,
            status=reservation.status.value,
            created_at=reservation.created_at,
            seat_count=len(reservation.reservation_seats)
        )
    except (NotFoundException, SeatAlreadyReservedException, CinemaException) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.get("/my-reservations", response_model=List[ReservationDetailResponse])
def get_my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all reservations for the authenticated user
    
    Args:
        db: Database session
        current_user: Authenticated user
    
    Returns:
        List of user's reservations with details
    """
    reservations = get_user_reservations(db, current_user)
    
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


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_existing_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Cancel a reservation
    
    Args:
        reservation_id: Reservation ID to cancel
        db: Database session
        current_user: Authenticated user
    
    Raises:
        HTTPException: If reservation not found or cannot be cancelled
    """
    try:
        cancel_reservation(db, reservation_id, current_user)
    except (NotFoundException, CinemaException) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
