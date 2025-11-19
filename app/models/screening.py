"""
Screening model
Represents movie screenings/showtimes
"""
from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import relationship

from app.database import Base


class Screening(Base):
    """Screening model representing a movie showing at a specific time in a room"""
    
    __tablename__ = "screenings"
    
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    start_time = Column(DateTime, nullable=False, index=True)
    price = Column(Numeric(10, 2), nullable=False)  # Ticket price
    
    # Relationships
    movie = relationship("Movie", back_populates="screenings")
    room = relationship("Room", back_populates="screenings")
    reservations = relationship("Reservation", back_populates="screening")
