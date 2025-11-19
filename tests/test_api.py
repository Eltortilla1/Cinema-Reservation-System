"""
Basic integration tests for the Cinema Reservation System
Tests core functionality of the API endpoints
"""
import pytest
from httpx import AsyncClient
from fastapi import status

from app.main import app

# Base URL for tests
BASE_URL = "http://test"


@pytest.mark.asyncio
async def test_health_check():
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        response = await client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        response = await client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "version" in data


@pytest.mark.asyncio
async def test_list_movies():
    """Test listing movies (public endpoint)"""
    async with AsyncClient(app=app, base_url=BASE_URL, follow_redirects=True) as client:
        response = await client.get("/api/movies")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)


@pytest.mark.asyncio
async def test_list_screenings():
    """Test listing screenings (public endpoint)"""
    async with AsyncClient(app=app, base_url=BASE_URL, follow_redirects=True) as client:
        response = await client.get("/api/screenings")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)


@pytest.mark.asyncio
async def test_admin_login():
    """Test admin login"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        response = await client.post(
            "/api/auth/login",
            json={"email": "admin@cinema.com", "password": "admin123"}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_invalid_login():
    """Test login with invalid credentials"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        response = await client.post(
            "/api/auth/login",
            json={"email": "admin@cinema.com", "password": "wrongpassword"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_protected_endpoint_without_auth():
    """Test that protected endpoints require authentication"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        # Try to access reservations without token
        response = await client.get("/api/reservations/my-reservations")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_user_registration():
    """Test user registration"""
    async with AsyncClient(app=app, base_url=BASE_URL) as client:
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "testuser@test.com",
                "password": "testpass123",
                "full_name": "Test User"
            }
        )
        # Should succeed or fail with 400 if user already exists
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST]


@pytest.mark.asyncio
async def test_get_movie_details():
    """Test getting movie details by ID"""
    async with AsyncClient(app=app, base_url=BASE_URL, follow_redirects=True) as client:
        # First get list to find a valid ID
        list_response = await client.get("/api/movies")
        movies = list_response.json()
        
        if movies:
            movie_id = movies[0]["id"]
            response = await client.get(f"/api/movies/{movie_id}")
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == movie_id
            assert "title" in data


@pytest.mark.asyncio
async def test_get_screening_seats():
    """Test getting seat availability for a screening"""
    async with AsyncClient(app=app, base_url=BASE_URL, follow_redirects=True) as client:
        # First get screenings to find a valid ID
        list_response = await client.get("/api/screenings")
        screenings = list_response.json()
        
        if screenings:
            screening_id = screenings[0]["id"]
            response = await client.get(f"/api/screenings/{screening_id}/seats")
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            
            # Check seat structure
            if data:
                seat = data[0]
                assert "id" in seat
                assert "row" in seat
                assert "number" in seat
                assert "is_available" in seat
