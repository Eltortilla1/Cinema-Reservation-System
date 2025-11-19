"""
Reservation models
Represents user reservations with their seats
"""
from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum, Table
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class ReservationStatus(str, enum.Enum):
    """Reservation status enumeration"""
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


# Many-to-many relationship table between reservations and seats
class ReservationSeat(Base):
    """Association table for reservation-seat relationship"""
    
    __tablename__ = "reservation_seats"
    
    reservation_id = Column(Integer, ForeignKey("reservations.id"), primary_key=True)
    seat_id = Column(Integer, ForeignKey("seats.id"), primary_key=True)
    
    # Relationships
    reservation = relationship("Reservation", back_populates="reservation_seats")
    seat = relationship("Seat", back_populates="reservation_seats")


class Reservation(Base):
    """Reservation model representing a user's booking"""
    
    __tablename__ = "reservations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    screening_id = Column(Integer, ForeignKey("screenings.id"), nullable=False)
    status = Column(Enum(ReservationStatus), default=ReservationStatus.CONFIRMED, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="reservations")
    screening = relationship("Screening", back_populates="reservations")
    reservation_seats = relationship("ReservationSeat", back_populates="reservation")
