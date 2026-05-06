"""
Authentication service handling JWT tokens, password verification, and user authentication.
Business logic for authentication operations.
"""
from datetime import timedelta
from typing import Optional
from bson import ObjectId

from app.utils.security import create_access_token, decode_access_token, verify_password
from app.config import settings


class AuthService:
    """Service class for authentication business logic."""
    
    @staticmethod
    async def authenticate_user(user_collection, email: str, password: str) -> Optional[dict]:
        """
        Authenticate a user with email and password.
        
        Args:
            user_collection: MongoDB collection for users
            email: User's email address
            password: Plain text password
            
        Returns:
            User dict if authentication successful, None otherwise
        """
        # Find user by email
        user = await user_collection.find_one({"email": email.lower()})
        
        if not user:
            return None
        
        # Verify password
        if not verify_password(password, user.get("hashed_password", "")):
            return None
        
        # Return user data without hashed password
        return {
            "id": str(user["_id"]),
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    
    @staticmethod
    async def generate_token(user_data: dict) -> str:
        """
        Generate JWT access token for authenticated user.
        
        Args:
            user_data: Dictionary containing user information
            
        Returns:
            Encoded JWT token string
        """
        # Create token payload
        to_encode = {
            "sub": user_data["id"],
            "email": user_data["email"],
            "role": user_data["role"]
        }
        
        # Set expiration
        expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
        token = create_access_token(to_encode, expires_delta)
        
        return token
    
    @staticmethod
    async def verify_token(token: str) -> Optional[dict]:
        """
        Verify and decode JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload if valid, None otherwise
        """
        payload = decode_access_token(token)
        
        if not payload:
            return None
        
        # Extract user info from token
        user_id = payload.get("sub")
        email = payload.get("email")
        role = payload.get("role")
        
        if not user_id or not email:
            return None
        
        return {
            "id": user_id,
            "email": email,
            "role": role
        }
