"""
Seed data script
Populates the database with initial data including:
- Admin user
- Sample genres
- Sample movies
- Rooms with seats
- Sample screenings
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.append(str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import engine, SessionLocal, Base
from app.models import User, Movie, Genre, Room, Seat, Screening
from app.models.user import UserRole
from app.utils.security import hash_password
from app.config import settings


def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created")


def create_admin_user(db: Session):
    """Create default admin user"""
    print("\nCreating admin user...")
    
    # Check if admin already exists
    existing_admin = db.query(User).filter(User.email == settings.default_admin_email).first()
    if existing_admin:
        print(f"✓ Admin user already exists: {settings.default_admin_email}")
        return existing_admin
    
    admin = User(
        email=settings.default_admin_email,
        password_hash=hash_password(settings.default_admin_password),
        full_name="System Administrator",
        role=UserRole.ADMIN
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    
    print(f"✓ Admin user created: {settings.default_admin_email}")
    print(f"  Password: {settings.default_admin_password}")
    return admin


def create_genres(db: Session):
    """Create sample genres"""
    print("\nCreating genres...")
    
    genre_names = ["Action", "Comedy", "Drama", "Horror", "Sci-Fi", "Thriller", "Romance", "Animation"]
    genres = []
    
    for name in genre_names:
        existing = db.query(Genre).filter(Genre.name == name).first()
        if existing:
            genres.append(existing)
        else:
            genre = Genre(name=name)
            db.add(genre)
            genres.append(genre)
    
    db.commit()
    print(f"✓ Created {len(genre_names)} genres")
    return genres


def create_movies(db: Session, genres: list):
    """Create sample movies"""
    print("\nCreating movies...")
    
    movies_data = [
        {
            "title": "The Matrix Resurrections",
            "description": "Return to a world of two realities: one, everyday life; the other, what lies behind it.",
            "duration_minutes": 148,
            "genre_indices": [0, 4, 5]  # Action, Sci-Fi, Thriller
        },
        {
            "title": "Spider-Man: No Way Home",
            "description": "With Spider-Man's identity now revealed, Peter asks Doctor Strange for help.",
            "duration_minutes": 148,
            "genre_indices": [0, 4]  # Action, Sci-Fi
        },
        {
            "title": "Don't Look Up",
            "description": "Two astronomers discover a comet heading towards Earth and go on a media tour to warn mankind.",
            "duration_minutes": 138,
            "genre_indices": [1, 2]  # Comedy, Drama
        },
        {
            "title": "The Batman",
            "description": "When the Riddler kills a key figure in Gotham, Batman begins an investigation.",
            "duration_minutes": 176,
            "genre_indices": [0, 5]  # Action, Thriller
        },
        {
            "title": "Encanto",
            "description": "A young Colombian girl must face the frustration of being the only member of her family without magical powers.",
            "duration_minutes": 102,
            "genre_indices": [7, 1]  # Animation, Comedy
        }
    ]
    
    movies = []
    for movie_data in movies_data:
        existing = db.query(Movie).filter(Movie.title == movie_data["title"]).first()
        if existing:
            movies.append(existing)
            continue
        
        movie_genres = [genres[i] for i in movie_data["genre_indices"]]
        movie = Movie(
            title=movie_data["title"],
            description=movie_data["description"],
            duration_minutes=movie_data["duration_minutes"],
            genres=movie_genres
        )
        db.add(movie)
        movies.append(movie)
    
    db.commit()
    print(f"✓ Created {len(movies_data)} movies")
    return movies


def create_rooms_and_seats(db: Session):
    """Create rooms with seats"""
    print("\nCreating rooms and seats...")
    
    rooms_data = [
        {"name": "Room 1", "capacity": 50, "rows": 5, "seats_per_row": 10},
        {"name": "Room 2", "capacity": 30, "rows": 3, "seats_per_row": 10},
        {"name": "Room 3", "capacity": 80, "rows": 8, "seats_per_row": 10}
    ]
    
    rooms = []
    for room_data in rooms_data:
        existing = db.query(Room).filter(Room.name == room_data["name"]).first()
        if existing:
            rooms.append(existing)
            continue
        
        room = Room(name=room_data["name"], capacity=room_data["capacity"])
        db.add(room)
        db.flush()  # Get room ID
        
        # Create seats
        row_letters = "ABCDEFGHIJ"
        for row_idx in range(room_data["rows"]):
            for seat_num in range(1, room_data["seats_per_row"] + 1):
                seat = Seat(
                    room_id=room.id,
                    row=row_letters[row_idx],
                    number=seat_num
                )
                db.add(seat)
        
        rooms.append(room)
    
    db.commit()
    print(f"✓ Created {len(rooms_data)} rooms with seats")
    return rooms


def create_screenings(db: Session, movies: list, rooms: list):
    """Create sample screenings"""
    print("\nCreating screenings...")
    
    # Create screenings for next 7 days
    base_date = datetime.now().replace(hour=14, minute=0, second=0, microsecond=0)
    
    screenings = []
    for day in range(7):
        for hour_offset in [0, 3, 6]:  # 2 PM, 5 PM, 8 PM
            screening_time = base_date + timedelta(days=day, hours=hour_offset)
            
            # Alternate movies and rooms
            movie = movies[(day + hour_offset) % len(movies)]
            room = rooms[(day + hour_offset) % len(rooms)]
            
            # Check if screening already exists
            existing = db.query(Screening).filter(
                Screening.movie_id == movie.id,
                Screening.room_id == room.id,
                Screening.start_time == screening_time
            ).first()
            
            if existing:
                screenings.append(existing)
                continue
            
            screening = Screening(
                movie_id=movie.id,
                room_id=room.id,
                start_time=screening_time,
                price=12.50
            )
            db.add(screening)
            screenings.append(screening)
    
    db.commit()
    print(f"✓ Created {len(screenings)} screenings")
    return screenings


def seed_database():
    """Main function to seed the database"""
    print("=" * 50)
    print("Cinema Reservation System - Database Seeding")
    print("=" * 50)
    
    # Create tables
    create_tables()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Seed data
        admin = create_admin_user(db)
        genres = create_genres(db)
        movies = create_movies(db, genres)
        rooms = create_rooms_and_seats(db)
        screenings = create_screenings(db, movies, rooms)
        
        print("\n" + "=" * 50)
        print("✓ Database seeding completed successfully!")
        print("=" * 50)
        print(f"\nAdmin credentials:")
        print(f"  Email: {settings.default_admin_email}")
        print(f"  Password: {settings.default_admin_password}")
        print(f"\nAPI Documentation: http://localhost:8000/docs")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n✗ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
