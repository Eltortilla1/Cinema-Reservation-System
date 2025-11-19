"""
Room and Seat models
Represents cinema rooms and their seats
"""
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Room(Base):
    """Cinema room model"""
    
    __tablename__ = "rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    
    # Relationships
    seats = relationship("Seat", back_populates="room")
    screenings = relationship("Screening", back_populates="room")


class Seat(Base):
    """Seat model representing individual seats in a room"""
    
    __tablename__ = "seats"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    row = Column(String, nullable=False)  # A, B, C, etc.
    number = Column(Integer, nullable=False)  # 1, 2, 3, etc.
    
    # Relationships
    room = relationship("Room", back_populates="seats")
    reservation_seats = relationship("ReservationSeat", back_populates="seat")
