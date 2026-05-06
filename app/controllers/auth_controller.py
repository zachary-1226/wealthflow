"""
Authentication controller handling HTTP requests and responses.
Thin layer that delegates business logic to auth_service.
"""
from fastapi import status

from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.utils.exceptions import UnauthorizedException
from app.core.responses import format_success_response


class AuthController:
    """Controller for authentication endpoints."""
    
    @staticmethod
    async def login(user_collection, login_data: LoginRequest) -> dict:
        """
        Handle user login request.
        
        Args:
            user_collection: MongoDB users collection
            login_data: Login credentials
            
        Returns:
            JWT token and user data
        """
        # Authenticate user
        user = await AuthService.authenticate_user(
            user_collection,
            login_data.email,
            login_data.password
        )
        
        if not user:
            raise UnauthorizedException("Invalid email or password")
        
        # Generate token
        access_token = await AuthService.generate_token(user)
        
        # Format response
        return format_success_response(
            data={
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"]
                }
            },
            message="Login successful"
        )
    
    @staticmethod
    async def register(user_collection, register_data: RegisterRequest) -> dict:
        """
        Handle user registration request.
        
        Args:
            user_collection: MongoDB users collection
            register_data: Registration details
            
        Returns:
            JWT token and user data
        """
        # Create user (default role: viewer)
        user = await UserService.create_user(
            user_collection,
            name=register_data.name,
            email=register_data.email,
            password=register_data.password,
            role="viewer"
        )
        
        # Generate token
        access_token = await AuthService.generate_token(user)
        
        # Format response
        return format_success_response(
            data={
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"]
                }
            },
            message="Registration successful",
        )
