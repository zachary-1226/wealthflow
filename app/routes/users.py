"""
User management routes (admin only).
Handles HTTP endpoints for user CRUD operations with RBAC enforcement.
"""
from fastapi import APIRouter, Depends

from app.schemas.user import UserCreate, UserUpdate
from app.controllers.user_controller import UserController
from app.dependencies import get_collections, require_admin, CurrentUser

router = APIRouter(prefix="/users", tags=["User Management"])


@router.get("")
async def get_all_users(
    page: int = 1,
    limit: int = 20,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Get all users with pagination (admin only).
    
    **Query Parameters:**
    - page: Page number (default: 1)
    - limit: Items per page (default: 20, max: 100)
    
    **Response:**
    - Paginated list of users
    """
    return await UserController.get_all_users(
        collections["users"],
        page=page,
        limit=limit
    )


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Get user by ID (admin only).
    
    **Path Parameters:**
    - user_id: User's ObjectId
    
    **Response:**
    - User information
    """
    return await UserController.get_user_by_id(
        collections["users"],
        user_id
    )


@router.post("")
async def create_user(
    user_data: UserCreate,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Create a new user (admin only).
    
    **Request:**
    - name: User's full name
    - email: Unique email address
    - password: Password (min 6 characters)
    - role: User role (viewer/analyst/admin)
    
    **Response:**
    - Created user information
    """
    return await UserController.create_user(
        collections["users"],
        user_data
    )


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Update user fields (admin only).
    
    **Path Parameters:**
    - user_id: User's ObjectId
    
    **Request (all optional):**
    - name: New name
    - email: New email
    - role: New role
    - status: New status (active/inactive)
    - password: New password
    
    **Response:**
    - Updated user information
    """
    return await UserController.update_user(
        collections["users"],
        user_id,
        user_data
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Delete (deactivate) a user (admin only).
    
    **Path Parameters:**
    - user_id: User's ObjectId
    
    **Response:**
    - Success message
    """
    return await UserController.delete_user(
        collections["users"],
        user_id
    )
