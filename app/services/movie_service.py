"""
Movie service
Handles movie CRUD operations and business logic
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.movie import Movie, Genre
from app.schemas.movie import MovieCreate, MovieUpdate
from app.utils.exceptions import NotFoundException


def get_movies(db: Session, skip: int = 0, limit: int = 100) -> List[Movie]:
    """Get list of movies with pagination"""
    return db.query(Movie).offset(skip).limit(limit).all()


def get_movie_by_id(db: Session, movie_id: int) -> Movie:
    """
    Get movie by ID
    
    Raises:
        NotFoundException: If movie not found
    """
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise NotFoundException("Movie not found")
    return movie


def create_movie(db: Session, movie_data: MovieCreate) -> Movie:
    """
    Create a new movie
    
    Args:
        db: Database session
        movie_data: Movie creation data
    
    Returns:
        Created movie object
    """
    # Get genres if provided
    genres = []
    if movie_data.genre_ids:
        genres = db.query(Genre).filter(Genre.id.in_(movie_data.genre_ids)).all()
    
    # Create movie
    movie = Movie(
        title=movie_data.title,
        description=movie_data.description,
        image_url=movie_data.image_url,
        duration_minutes=movie_data.duration_minutes,
        genres=genres
    )
    
    db.add(movie)
    db.commit()
    db.refresh(movie)
    
    return movie


def update_movie(db: Session, movie_id: int, movie_data: MovieUpdate) -> Movie:
    """
    Update a movie
    
    Args:
        db: Database session
        movie_id: Movie ID to update
        movie_data: Updated movie data
    
    Returns:
        Updated movie object
    
    Raises:
        NotFoundException: If movie not found
    """
    movie = get_movie_by_id(db, movie_id)
    
    # Update fields if provided
    if movie_data.title is not None:
        movie.title = movie_data.title
    if movie_data.description is not None:
        movie.description = movie_data.description
    if movie_data.image_url is not None:
        movie.image_url = movie_data.image_url
    if movie_data.duration_minutes is not None:
        movie.duration_minutes = movie_data.duration_minutes
    
    # Update genres if provided
    if movie_data.genre_ids is not None:
        genres = db.query(Genre).filter(Genre.id.in_(movie_data.genre_ids)).all()
        movie.genres = genres
    
    db.commit()
    db.refresh(movie)
    
    return movie


def delete_movie(db: Session, movie_id: int) -> None:
    """
    Delete a movie
    
    Args:
        db: Database session
        movie_id: Movie ID to delete
    
    Raises:
        NotFoundException: If movie not found
    """
    movie = get_movie_by_id(db, movie_id)
    db.delete(movie)
    db.commit()


def get_or_create_genre(db: Session, genre_name: str) -> Genre:
    """Get existing genre or create new one"""
    genre = db.query(Genre).filter(Genre.name == genre_name).first()
    if not genre:
        genre = Genre(name=genre_name)
        db.add(genre)
        db.commit()
        db.refresh(genre)
    return genre
