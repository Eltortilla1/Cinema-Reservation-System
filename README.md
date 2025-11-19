# Cinema Reservation System

A RESTful API for managing cinema reservations with anti-overbooking protection built with FastAPI and PostgreSQL.

---

⚠️ **Disclaimer**:  
This project is a **practice project** created for the GitHub portfolio of [Eltortilla1](https://github.com/Eltortilla1). It is **not production-ready** and intentionally lacks certain features and optimizations to keep the implementation simple and focused on demonstrating backend development skills.

---

## 🎯 Features

- **User Authentication**: JWT-based authentication with role-based access control (User/Admin)
- **Movie Management**: CRUD operations for movies with genre categorization
- **Screening Management**: Create and manage movie screenings with pricing
- **Reservation System**: Book seats with real-time availability and anti-overbooking protection
- **Admin Dashboard**: Statistics, user management, and system overview
- **Anti-Overbooking**: Database-level locking prevents double-booking of seats

## 🛠️ Tech Stack

- **Python 3.8+**
- **FastAPI** - Modern web framework for building APIs
- **PostgreSQL** - Relational database
- **SQLAlchemy** - ORM for database operations
- **JWT** - Token-based authentication
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **PassLib** - Password hashing with bcrypt

## 📋 Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher (optional - SQLite works for development)
- pip (Python package manager)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Eltortilla1/Cinema-Reservation-System.git
cd cinema-reservation-system
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Database

**Option A: Using SQLite (Quick Start - Default)**

The project is pre-configured to use SQLite for development. Just copy the environment file:

```bash
cp .env.example .env
```

**Option B: Using Docker + PostgreSQL**

```bash
docker-compose up -d
```

Then update `.env`:
```env
DATABASE_URL=postgresql://cinema_user:cinema_pass@localhost:5432/cinema_db
```

**Option C: Local PostgreSQL**

Create a database manually:
```sql
CREATE DATABASE cinema_db;
CREATE USER cinema_user WITH PASSWORD 'cinema_pass';
GRANT ALL PRIVILEGES ON DATABASE cinema_db TO cinema_user;
```

### 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and update the values:
```env
# For SQLite (development)
DATABASE_URL=sqlite:///./cinema.db

# For PostgreSQL (production)
# DATABASE_URL=postgresql://cinema_user:cinema_pass@localhost:5432/cinema_db

SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEFAULT_ADMIN_EMAIL=admin@cinema.com
DEFAULT_ADMIN_PASSWORD=admin123
```

⚠️ **Security Note**: Generate a secure `SECRET_KEY`:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 6. Seed the Database

This creates tables and populates the database with sample data:

```bash
python scripts/seed_data.py
```

This will create:
- Admin user (email: admin@cinema.com, password: admin123)
- 8 movie genres
- 5 sample movies
- 3 cinema rooms with seats
- 21 screenings for the next 7 days

### 7. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | Login and get JWT token | No |

### Movies

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/movies` | List all movies | No |
| GET | `/api/movies/{id}` | Get movie details | No |
| POST | `/api/movies` | Create movie | Admin |
| PUT | `/api/movies/{id}` | Update movie | Admin |
| DELETE | `/api/movies/{id}` | Delete movie | Admin |

### Screenings

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/screenings` | List screenings (with filters) | No |
| GET | `/api/screenings/{id}/seats` | Get seat availability | No |
| POST | `/api/screenings` | Create screening | Admin |

### Reservations

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/reservations` | Create reservation | User |
| GET | `/api/reservations/my-reservations` | Get user's reservations | User |
| DELETE | `/api/reservations/{id}` | Cancel reservation | User |

### Admin

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/admin/reservations` | List all reservations | Admin |
| GET | `/api/admin/stats` | Get system statistics | Admin |
| GET | `/api/admin/screenings/{id}/stats` | Get screening stats | Admin |
| POST | `/api/admin/users/{id}/promote` | Promote user to admin | Admin |

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication. After logging in, include the token in the `Authorization` header:

```bash
Authorization: Bearer <your-token>
```

### Example: Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@cinema.com", "password": "admin123"}'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Example: Create Reservation

```bash
curl -X POST "http://localhost:8000/api/reservations" \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "screening_id": 1,
    "seat_ids": [1, 2, 3]
  }'
```

## 🔒 Anti-Overbooking System

The reservation system implements database-level row locking to prevent double-booking:

1. **SELECT FOR UPDATE**: Locks selected seats during transaction
2. **Validation**: Checks if seats are already reserved for the screening
3. **Atomic Transaction**: Creates reservation and seat associations atomically
4. **Rollback on Conflict**: Automatically rolls back if seats become unavailable

This ensures that concurrent requests cannot book the same seats.

## 📊 Database Schema

### Main Entities

- **Users**: Authentication and authorization
- **Movies**: Film information with genres
- **Genres**: Movie categorization (many-to-many with movies)
- **Rooms**: Cinema rooms with capacity
- **Seats**: Individual seats in rooms
- **Screenings**: Movie showtimes with pricing
- **Reservations**: User bookings with status
- **ReservationSeats**: Links reservations to specific seats

### Key Relationships

- Movie ↔ Genre (many-to-many)
- Screening → Movie (many-to-one)
- Screening → Room (many-to-one)
- Reservation → User (many-to-one)
- Reservation → Screening (many-to-one)
- Reservation ↔ Seat (many-to-many)

## 🧪 Testing

### Manual Testing

Visit http://localhost:8000/docs for interactive API documentation where you can test all endpoints.

**PowerShell Quick Tests:**

```powershell
# Test health endpoint
(Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing).Content

# Test movie listing
(Invoke-WebRequest -Uri "http://localhost:8000/api/movies" -UseBasicParsing).Content

# Test login
$body = @{email='admin@cinema.com'; password='admin123'} | ConvertTo-Json
(Invoke-WebRequest -Uri "http://localhost:8000/api/auth/login" -Method Post -Body $body -ContentType "application/json" -UseBasicParsing).Content
```

**Bash/curl Quick Tests:**

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test movie listing
curl http://localhost:8000/api/movies

# Test login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@cinema.com","password":"admin123"}'
```

## 📁 Project Structure

```
cinema-reservation-system/
├── app/
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── routers/          # API endpoints
│   ├── services/         # Business logic
│   ├── utils/            # Utilities (security, exceptions)
│   ├── config.py         # Configuration
│   ├── database.py       # Database setup
│   └── main.py           # FastAPI application
├── scripts/
│   └── seed_data.py      # Database seeding script
├── .env.example          # Example environment file
├── .gitignore           # Git ignore rules
├── docker-compose.yml   # Docker configuration
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🔧 Development

### Database Migrations

For production use, consider using Alembic for database migrations:

```bash
pip install alembic
alembic init alembic
# Configure alembic.ini and env.py
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### Code Style

- Comments in English
- Type hints for function parameters and return values
- Docstrings for complex functions
- Follow PEP 8 style guide

## ⚠️ Important Notes

- **Portfolio Project**: This is a practice/portfolio project, not production-ready
- **Security**: Default admin credentials should be changed immediately
- **SECRET_KEY**: Generate a secure key for any public deployment
- **Database**: SQLite is for development only - use PostgreSQL for production
- **Seed Data**: Sample data is for development/demo purposes
- **Rate Limiting**: Consider adding rate limiting for production
- **Logging**: Add proper logging and monitoring for production environments
- **CORS**: Update CORS settings in `app/main.py` for production

## 🚀 Deployment Tips

For production deployment:

1. Use PostgreSQL instead of SQLite
2. Set proper environment variables
3. Use a production ASGI server configuration
4. Enable HTTPS
5. Implement proper logging
6. Add rate limiting middleware
7. Use Docker for containerization
8. Set up proper backup strategies

## 👤 Author

Created as a portfolio project to demonstrate:

- FastAPI backend development
- RESTful API design
- Database modeling with SQLAlchemy
- JWT authentication
- Concurrent operation handling
- Clean code architecture

---

**Default Admin Credentials**:
- Email: `admin@cinema.com`
- Password: `admin123`

**API Documentation**: http://localhost:8000/docs after starting the server
