"""
Authentication routes for login and registration.
Handles HTTP endpoints for authentication operations.
"""
from fastapi import APIRouter, Depends

from app.schemas.auth import LoginRequest, RegisterRequest
from app.controllers.auth_controller import AuthController
from app.dependencies import get_collections

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
async def login(
    login_data: LoginRequest,
    collections: dict = Depends(get_collections)
):
    """
    Authenticate user and return JWT token.
    
    **Request:**
    - email: User's email address
    - password: User's password
    
    **Response:**
    - access_token: JWT token for authentication
    - token_type: Type of token (bearer)
    - user: User information (id, name, email, role)
    """
    return await AuthController.login(collections["users"], login_data)


@router.post("/register")
async def register(
    register_data: RegisterRequest,
    collections: dict = Depends(get_collections)
):
    """
    Register a new user account.
    
    Creates a new user with default role "viewer".
    
    **Request:**
    - name: User's full name
    - email: Unique email address
    - password: Password (min 6 characters)
    
    **Response:**
    - access_token: JWT token for authentication
    - token_type: Type of token (bearer)
    - user: User information (id, name, email, role)
    """
    return await AuthController.register(collections["users"], register_data)
