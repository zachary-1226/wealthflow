"""
Pydantic schemas for authentication request/response validation.
Handles login, registration, and token responses.
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.user import UserRole
from app.utils.validators import Validators


class LoginRequest(BaseModel):
    """Schema for user login request."""
    email: EmailStr
    password: str = Field(..., min_length=1)


class RegisterRequest(BaseModel):
    """Schema for user self-registration (creates viewer account)."""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        return Validators.validate_string_length(v, min_length=1, max_length=100)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        return v


class TokenResponse(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user: dict


class UserData(BaseModel):
    """Basic user data included in token response."""
    id: str
    name: str
    email: str
    role: UserRole
