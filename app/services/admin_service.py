"""
Admin service
Handles administrative operations and statistics
"""
from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from decimal import Decimal

from app.models.user import User, UserRole
from app.models.reservation import Reservation, ReservationSeat, ReservationStatus
from app.models.screening import Screening
from app.models.room import Room, Seat
from app.utils.exceptions import NotFoundException, ForbiddenException


def get_all_reservations(db: Session, skip: int = 0, limit: int = 100) -> List[Reservation]:
    """Get all reservations in the system"""
    return db.query(Reservation).offset(skip).limit(limit).all()


def promote_user_to_admin(db: Session, user_id: int) -> User:
    """
    Promote a user to admin role
    
    Args:
        db: Database session
        user_id: User ID to promote
    
    Returns:
        Updated user
    
    Raises:
        NotFoundException: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    
    user.role = UserRole.ADMIN
    db.commit()
    db.refresh(user)
    
    return user


def get_system_stats(db: Session) -> Dict:
    """
    Get system statistics
    
    Returns:
        Dictionary with various statistics
    """
    # Total users
    total_users = db.query(User).count()
    
    # Total reservations
    total_reservations = db.query(Reservation).filter(
        Reservation.status == ReservationStatus.CONFIRMED
    ).count()
    
    # Total revenue (sum of screening prices for confirmed reservations)
    revenue_query = db.query(
        func.sum(Screening.price * func.count(ReservationSeat.seat_id))
    ).join(Reservation).join(ReservationSeat).filter(
        Reservation.status == ReservationStatus.CONFIRMED
    ).group_by(Reservation.id)
    
    total_revenue = db.query(func.sum(revenue_query.subquery().c.sum)).scalar() or Decimal('0.00')
    
    # Average occupancy rate
    total_screenings = db.query(Screening).count()
    
    if total_screenings > 0:
        # Calculate average seats reserved per screening
        reserved_seats = db.query(func.count(ReservationSeat.seat_id)).join(Reservation).filter(
            Reservation.status == ReservationStatus.CONFIRMED
        ).scalar() or 0
        
        # Get average room capacity
        avg_capacity = db.query(func.avg(Room.capacity)).scalar() or 0
        
        occupancy_rate = (reserved_seats / (total_screenings * avg_capacity) * 100) if avg_capacity > 0 else 0
    else:
        occupancy_rate = 0
    
    return {
        "total_users": total_users,
        "total_reservations": total_reservations,
        "total_revenue": float(total_revenue),
        "total_screenings": total_screenings,
        "average_occupancy_rate": round(occupancy_rate, 2)
    }


def get_screening_stats(db: Session, screening_id: int) -> Dict:
    """
    Get statistics for a specific screening
    
    Args:
        db: Database session
        screening_id: Screening ID
    
    Returns:
        Dictionary with screening statistics
    
    Raises:
        NotFoundException: If screening not found
    """
    screening = db.query(Screening).filter(Screening.id == screening_id).first()
    if not screening:
        raise NotFoundException("Screening not found")
    
    # Total seats in room
    total_seats = db.query(Seat).filter(Seat.room_id == screening.room_id).count()
    
    # Reserved seats
    reserved_seats = db.query(ReservationSeat).join(Reservation).filter(
        and_(
            Reservation.screening_id == screening_id,
            Reservation.status == ReservationStatus.CONFIRMED
        )
    ).count()
    
    # Revenue for this screening
    revenue = reserved_seats * float(screening.price)
    
    # Occupancy rate
    occupancy_rate = (reserved_seats / total_seats * 100) if total_seats > 0 else 0
    
    return {
        "screening_id": screening_id,
        "movie_title": screening.movie.title,
        "start_time": screening.start_time.isoformat(),
        "room_name": screening.room.name,
        "total_seats": total_seats,
        "reserved_seats": reserved_seats,
        "available_seats": total_seats - reserved_seats,
        "occupancy_rate": round(occupancy_rate, 2),
        "revenue": revenue
    }
