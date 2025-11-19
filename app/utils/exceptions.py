"""
Custom exceptions for the application
"""


class CinemaException(Exception):
    """Base exception for cinema application"""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(CinemaException):
    """Exception for resource not found"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class UnauthorizedException(CinemaException):
    """Exception for unauthorized access"""
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, status_code=401)


class ForbiddenException(CinemaException):
    """Exception for forbidden access"""
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, status_code=403)


class SeatAlreadyReservedException(CinemaException):
    """Exception for already reserved seats"""
    def __init__(self, message: str = "One or more seats are already reserved"):
        super().__init__(message, status_code=409)


class InvalidCredentialsException(CinemaException):
    """Exception for invalid login credentials"""
    def __init__(self, message: str = "Invalid email or password"):
        super().__init__(message, status_code=401)
