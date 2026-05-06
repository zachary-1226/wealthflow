"""
Custom validators for Pydantic schemas.
Provides reusable validation logic for common fields.
"""
from datetime import datetime
from pydantic import field_validator
import re


class Validators:
    """Collection of reusable field validators."""
    
    @staticmethod
    def validate_email(value: str) -> str:
        """Validate email format."""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, value):
            raise ValueError('Invalid email format')
        return value.lower()
    
    @staticmethod
    def validate_positive_amount(value: float) -> float:
        """Validate that amount is positive."""
        if value <= 0:
            raise ValueError('Amount must be greater than zero')
        return value
    
    @staticmethod
    def validate_non_negative_amount(value: float) -> float:
        """Validate that amount is non-negative."""
        if value < 0:
            raise ValueError('Amount cannot be negative')
        return value
    
    @staticmethod
    def validate_date_not_future(value: datetime) -> datetime:
        """Validate that date is not in the future."""
        if value > datetime.utcnow():
            raise ValueError('Date cannot be in the future')
        return value
    
    @staticmethod
    def validate_string_length(value: str, min_length: int = 1, max_length: int = 500) -> str:
        """Validate string length within bounds."""
        if len(value.strip()) < min_length:
            raise ValueError(f'String must be at least {min_length} characters')
        if len(value) > max_length:
            raise ValueError(f'String cannot exceed {max_length} characters')
        return value.strip()
