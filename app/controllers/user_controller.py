"""
User controller handling HTTP requests and responses for user management.
Thin layer that delegates business logic to user_service.
"""
from typing import List

from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService
from app.core.responses import format_success_response, PaginatedResponse


class UserController:
    """Controller for user management endpoints (admin only)."""
    
    @staticmethod
    async def create_user(user_collection, user_data: UserCreate) -> dict:
        """
        Handle user creation request.
        
        Args:
            user_collection: MongoDB users collection
            user_data: User creation details
            
        Returns:
            Created user data
        """
        user = await UserService.create_user(
            user_collection,
            name=user_data.name,
            email=user_data.email,
            password=user_data.password,
            role=user_data.role
        )
        
        return format_success_response(
            data=user,
            message="User created successfully"
        )
    
    @staticmethod
    async def get_all_users(user_collection, page: int, limit: int) -> dict:
        """
        Handle get all users request.
        
        Args:
            user_collection: MongoDB users collection
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated list of users
        """
        users, total = await UserService.get_all_users(
            user_collection,
            page=page,
            limit=limit
        )
        
        response = PaginatedResponse.create(
            data=users,
            total=total,
            page=page,
            limit=limit
        )
        
        return format_success_response(
            data=response.model_dump(),
            message="Users retrieved successfully"
        )
    
    @staticmethod
    async def get_user_by_id(user_collection, user_id: str) -> dict:
        """
        Handle get user by ID request.
        
        Args:
            user_collection: MongoDB users collection
            user_id: User's ObjectId
            
        Returns:
            User data
        """
        user = await UserService.get_user_by_id(user_collection, user_id)
        
        if not user:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("User not found")
        
        return format_success_response(
            data=user,
            message="User retrieved successfully"
        )
    
    @staticmethod
    async def update_user(user_collection, user_id: str, user_data: UserUpdate) -> dict:
        """
        Handle user update request.
        
        Args:
            user_collection: MongoDB users collection
            user_id: User's ObjectId
            user_data: Update details
            
        Returns:
            Updated user data
        """
        # Convert to dict, excluding None values
        update_dict = user_data.model_dump(exclude_none=True)
        
        if not update_dict:
            from app.utils.exceptions import ValidationException
            raise ValidationException("No fields to update")
        
        user = await UserService.update_user(
            user_collection,
            user_id,
            update_dict
        )
        
        if not user:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("User not found")
        
        return format_success_response(
            data=user,
            message="User updated successfully"
        )
    
    @staticmethod
    async def delete_user(user_collection, user_id: str) -> dict:
        """
        Handle user deletion request.
        
        Args:
            user_collection: MongoDB users collection
            user_id: User's ObjectId
            
        Returns:
            Success message
        """
        success = await UserService.delete_user(user_collection, user_id)
        
        if not success:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("User not found")
        
        return format_success_response(
            message="User deleted successfully"
        )
