"""
Screening service
Handles screening operations and seat availability
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.screening import Screening
from app.models.room import Room, Seat
from app.models.reservation import Reservation, ReservationSeat, ReservationStatus
from app.schemas.screening import ScreeningCreate, SeatResponse
from app.utils.exceptions import NotFoundException


def get_screenings(
    db: Session,
    movie_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Screening]:
    """
    Get list of screenings with optional filters
    
    Args:
        db: Database session
        movie_id: Filter by movie ID
        start_date: Filter screenings after this date
        skip: Pagination offset
        limit: Pagination limit
    
    Returns:
        List of screenings
    """
    query = db.query(Screening)
    
    if movie_id:
        query = query.filter(Screening.movie_id == movie_id)
    
    if start_date:
        query = query.filter(Screening.start_time >= start_date)
    
    return query.order_by(Screening.start_time).offset(skip).limit(limit).all()


def get_screening_by_id(db: Session, screening_id: int) -> Screening:
    """
    Get screening by ID
    
    Raises:
        NotFoundException: If screening not found
    """
    screening = db.query(Screening).filter(Screening.id == screening_id).first()
    if not screening:
        raise NotFoundException("Screening not found")
    return screening


def create_screening(db: Session, screening_data: ScreeningCreate) -> Screening:
    """Create a new screening"""
    screening = Screening(**screening_data.model_dump())
    db.add(screening)
    db.commit()
    db.refresh(screening)
    return screening


def get_screening_seats(db: Session, screening_id: int) -> List[SeatResponse]:
    """
    Get all seats for a screening with availability status
    
    Args:
        db: Database session
        screening_id: Screening ID
    
    Returns:
        List of seats with availability
    
    Raises:
        NotFoundException: If screening not found
    """
    screening = get_screening_by_id(db, screening_id)
    
    # Get all seats in the room
    seats = db.query(Seat).filter(Seat.room_id == screening.room_id).all()
    
    # Get reserved seat IDs for this screening
    reserved_seat_ids = db.query(ReservationSeat.seat_id).join(Reservation).filter(
        and_(
            Reservation.screening_id == screening_id,
            Reservation.status == ReservationStatus.CONFIRMED
        )
    ).all()
    reserved_seat_ids = {seat_id for (seat_id,) in reserved_seat_ids}
    
    # Build response with availability
    seat_responses = []
    for seat in seats:
        seat_responses.append(
            SeatResponse(
                id=seat.id,
                row=seat.row,
                number=seat.number,
                is_available=seat.id not in reserved_seat_ids
            )
        )
    
    return seat_responses


def count_available_seats(db: Session, screening_id: int) -> int:
    """Count available seats for a screening"""
    screening = get_screening_by_id(db, screening_id)
    
    # Total seats in room
    total_seats = db.query(Seat).filter(Seat.room_id == screening.room_id).count()
    
    # Reserved seats
    reserved_seats = db.query(ReservationSeat).join(Reservation).filter(
        and_(
            Reservation.screening_id == screening_id,
            Reservation.status == ReservationStatus.CONFIRMED
        )
    ).count()
    
    return total_seats - reserved_seats
