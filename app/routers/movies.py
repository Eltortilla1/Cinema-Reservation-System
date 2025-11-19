"""
Movie router
Handles movie CRUD endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.movie import MovieCreate, MovieUpdate, MovieResponse
from app.services.movie_service import (
    get_movies,
    get_movie_by_id,
    create_movie,
    update_movie,
    delete_movie
)
from app.utils.security import require_admin
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/api/movies", tags=["Movies"])


@router.get("/", response_model=List[MovieResponse])
def list_movies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Get list of all movies (public endpoint)
    
    Args:
        skip: Number of records to skip for pagination
        limit: Maximum number of records to return
        db: Database session
    
    Returns:
        List of movies
    """
    movies = get_movies(db, skip, limit)
    return movies


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    """
    Get movie details by ID (public endpoint)
    
    Args:
        movie_id: Movie ID
        db: Database session
    
    Returns:
        Movie details
    
    Raises:
        HTTPException: If movie not found
    """
    try:
        movie = get_movie_by_id(db, movie_id)
        return movie
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
def create_new_movie(
    movie_data: MovieCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Create a new movie (admin only)
    
    Args:
        movie_data: Movie creation data
        db: Database session
    
    Returns:
        Created movie
    """
    movie = create_movie(db, movie_data)
    return movie


@router.put("/{movie_id}", response_model=MovieResponse)
def update_existing_movie(
    movie_id: int,
    movie_data: MovieUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Update a movie (admin only)
    
    Args:
        movie_id: Movie ID to update
        movie_data: Updated movie data
        db: Database session
    
    Returns:
        Updated movie
    
    Raises:
        HTTPException: If movie not found
    """
    try:
        movie = update_movie(db, movie_id, movie_data)
        return movie
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    """
    Delete a movie (admin only)
    
    Args:
        movie_id: Movie ID to delete
        db: Database session
    
    Raises:
        HTTPException: If movie not found
    """
    try:
        delete_movie(db, movie_id)
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
