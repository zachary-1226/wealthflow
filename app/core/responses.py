"""
Standardized API response handlers.
Provides consistent response formats for all endpoints.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class APIResponse(BaseModel):
    """Standard API response wrapper."""
    success: bool = True
    message: str = "Operation successful"
    data: Optional[Any] = None


class PaginatedResponse(BaseModel):
    """Paginated response with metadata."""
    success: bool = True
    message: str = "Operation successful"
    data: List[Any] = []
    total: int = 0
    page: int = 1
    limit: int = 20
    pages_count: int = 0
    
    @classmethod
    def create(
        cls,
        data: List[Any],
        total: int,
        page: int = 1,
        limit: int = 20
    ) -> "PaginatedResponse":
        """Create a paginated response with calculated page count."""
        pages_count = (total + limit - 1) // limit if limit > 0 else 0
        return cls(
            data=data,
            total=total,
            page=page,
            limit=limit,
            pages_count=pages_count
        )


class ErrorResponse(BaseModel):
    """Standard error response format."""
    success: bool = False
    message: str
    detail: Optional[Any] = None
    status_code: int


def format_success_response(data: Any = None, message: str = "Success") -> dict:
    """Format a success response."""
    return {
        "success": True,
        "message": message,
        "data": data
    }


def format_error_response(message: str, detail: Any = None, status_code: int = 400) -> dict:
    """Format an error response."""
    return {
        "success": False,
        "message": message,
        "detail": detail,
        "status_code": status_code
    }
