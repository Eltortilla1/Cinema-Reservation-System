"""
FastAPI application main entry point
Configures the application and includes all routers
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, movies, screenings, reservations, admin
from app.utils.exceptions import CinemaException

# Create FastAPI application
app = FastAPI(
    title="Cinema Reservation System",
    description="API for managing cinema reservations with anti-overbooking protection",
    version="1.0.0"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler for custom exceptions
@app.exception_handler(CinemaException)
async def cinema_exception_handler(request: Request, exc: CinemaException):
    """Handle custom cinema exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message}
    )


# Include routers
app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(screenings.router)
app.include_router(reservations.router)
app.include_router(admin.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Cinema Reservation System API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
