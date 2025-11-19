"""
Reservation service
Handles reservation creation and management with anti-overbooking logic
"""
from typing import List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.reservation import Reservation, ReservationSeat, ReservationStatus
from app.models.room import Seat
from app.models.user import User
from app.schemas.reservation import ReservationCreate
from app.services.screening_service import get_screening_by_id
from app.utils.exceptions import NotFoundException, SeatAlreadyReservedException, CinemaException


def create_reservation(db: Session, user: User, reservation_data: ReservationCreate) -> Reservation:
    """
    Create a new reservation with anti-overbooking protection
    
    Uses database row-level locking to prevent race conditions
    
    Args:
        db: Database session
        user: User making the reservation
        reservation_data: Reservation data including seat IDs
    
    Returns:
        Created reservation
    
    Raises:
        NotFoundException: If screening or seats not found
        SeatAlreadyReservedException: If any seat is already reserved
        CinemaException: If seats don't belong to screening's room
    """
    # Verify screening exists
    screening = get_screening_by_id(db, reservation_data.screening_id)
    
    # Verify screening hasn't started
    if screening.start_time <= datetime.utcnow():
        raise CinemaException("Cannot reserve seats for past or ongoing screenings")
    
    # Start transaction with row-level locking
    try:
        # Get seats with FOR UPDATE lock to prevent concurrent reservations
        seats = db.query(Seat).filter(
            Seat.id.in_(reservation_data.seat_ids)
        ).with_for_update().all()
        
        if len(seats) != len(reservation_data.seat_ids):
            raise NotFoundException("One or more seats not found")
        
        # Verify all seats belong to the screening's room
        if any(seat.room_id != screening.room_id for seat in seats):
            raise CinemaException("Selected seats do not belong to the screening's room")
        
        # Check if any seat is already reserved for this screening
        existing_reservations = db.query(ReservationSeat).join(Reservation).filter(
            and_(
                ReservationSeat.seat_id.in_(reservation_data.seat_ids),
                Reservation.screening_id == reservation_data.screening_id,
                Reservation.status == ReservationStatus.CONFIRMED
            )
        ).all()
        
        if existing_reservations:
            raise SeatAlreadyReservedException()
        
        # Create reservation
        reservation = Reservation(
            user_id=user.id,
            screening_id=reservation_data.screening_id,
            status=ReservationStatus.CONFIRMED
        )
        db.add(reservation)
        db.flush()  # Get reservation ID without committing
        
        # Create reservation-seat associations
        for seat_id in reservation_data.seat_ids:
            reservation_seat = ReservationSeat(
                reservation_id=reservation.id,
                seat_id=seat_id
            )
            db.add(reservation_seat)
        
        db.commit()
        db.refresh(reservation)
        
        return reservation
        
    except Exception as e:
        db.rollback()
        raise e


def get_user_reservations(db: Session, user: User) -> List[Reservation]:
    """Get all reservations for a user"""
    return db.query(Reservation).filter(Reservation.user_id == user.id).all()


def get_reservation_by_id(db: Session, reservation_id: int, user: User) -> Reservation:
    """
    Get reservation by ID (user can only access their own)
    
    Raises:
        NotFoundException: If reservation not found or doesn't belong to user
    """
    reservation = db.query(Reservation).filter(
        and_(
            Reservation.id == reservation_id,
            Reservation.user_id == user.id
        )
    ).first()
    
    if not reservation:
        raise NotFoundException("Reservation not found")
    
    return reservation


def cancel_reservation(db: Session, reservation_id: int, user: User) -> Reservation:
    """
    Cancel a reservation
    
    Args:
        db: Database session
        reservation_id: Reservation ID to cancel
        user: User requesting cancellation
    
    Returns:
        Cancelled reservation
    
    Raises:
        NotFoundException: If reservation not found
        CinemaException: If screening has already started
    """
    reservation = get_reservation_by_id(db, reservation_id, user)
    
    # Check if already cancelled
    if reservation.status == ReservationStatus.CANCELLED:
        raise CinemaException("Reservation is already cancelled")
    
    # Check if screening hasn't started
    if reservation.screening.start_time <= datetime.utcnow():
        raise CinemaException("Cannot cancel reservation for past or ongoing screenings")
    
    reservation.status = ReservationStatus.CANCELLED
    db.commit()
    db.refresh(reservation)
    
    return reservation
