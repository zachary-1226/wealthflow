"""
User service handling CRUD operations and business logic for users.
All user-related database operations go through this service.
"""
from typing import List, Optional
from bson import ObjectId
from datetime import datetime

from app.models.user import UserRole, UserStatus
from app.utils.security import hash_password
from app.utils.exceptions import NotFoundException, ConflictException


class UserService:
    """Service class for user business logic."""
    
    @staticmethod
    async def create_user(
        user_collection,
        name: str,
        email: str,
        password: str,
        role: UserRole = UserRole.VIEWER
    ) -> dict:
        """
        Create a new user with validation.
        
        Args:
            user_collection: MongoDB collection for users
            name: User's full name
            email: Unique email address
            password: Plain text password (will be hashed)
            role: User role (default: viewer)
            
        Returns:
            Created user data
            
        Raises:
            ConflictException: If email already exists
        """
        # Check if email already exists
        existing_user = await user_collection.find_one({"email": email.lower()})
        if existing_user:
            raise ConflictException("Email already registered")
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Create user document
        user_doc = {
            "name": name,
            "email": email.lower(),
            "hashed_password": hashed_password,
            "role": role.value,
            "status": UserStatus.ACTIVE.value,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Insert into database
        result = await user_collection.insert_one(user_doc)
        
        # Return created user without password
        return {
            "id": str(result.inserted_id),
            "name": name,
            "email": email.lower(),
            "role": role.value,
            "status": UserStatus.ACTIVE.value,
            "created_at": user_doc["created_at"],
            "updated_at": user_doc["updated_at"]
        }
    
    @staticmethod
    async def get_user_by_id(user_collection, user_id: str) -> Optional[dict]:
        """
        Get user by ID.
        
        Args:
            user_collection: MongoDB collection for users
            user_id: User's ObjectId as string
            
        Returns:
            User data if found, None otherwise
        """
        try:
            user = await user_collection.find_one({"_id": ObjectId(user_id)})
            
            if not user:
                return None
            
            return {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "status": user["status"],
                "created_at": user["created_at"],
                "updated_at": user["updated_at"]
            }
        except Exception:
            return None
    
    @staticmethod
    async def get_user_by_email(user_collection, email: str) -> Optional[dict]:
        """
        Get user by email.
        
        Args:
            user_collection: MongoDB collection for users
            email: User's email address
            
        Returns:
            User data if found, None otherwise
        """
        user = await user_collection.find_one({"email": email.lower()})
        
        if not user:
            return None
        
        return {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "status": user["status"],
            "created_at": user["created_at"],
            "updated_at": user["updated_at"]
        }
    
    @staticmethod
    async def get_all_users(
        user_collection,
        page: int = 1,
        limit: int = 20
    ) -> tuple[List[dict], int]:
        """
        Get all users with pagination.
        
        Args:
            user_collection: MongoDB collection for users
            page: Page number (1-indexed)
            limit: Number of items per page
            
        Returns:
            Tuple of (users list, total count)
        """
        skip = (page - 1) * limit
        
        # Get total count
        total = await user_collection.count_documents({})
        
        # Get paginated users
        cursor = user_collection.find({}).skip(skip).limit(limit)
        users = []
        
        async for user in cursor:
            users.append({
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "status": user["status"],
                "created_at": user["created_at"],
                "updated_at": user["updated_at"]
            })
        
        return users, total
    
    @staticmethod
    async def update_user(
        user_collection,
        user_id: str,
        update_data: dict
    ) -> Optional[dict]:
        """
        Update user fields.
        
        Args:
            user_collection: MongoDB collection for users
            user_id: User's ObjectId as string
            update_data: Dictionary of fields to update
            
        Returns:
            Updated user data if successful, None otherwise
            
        Raises:
            NotFoundException: If user not found
            ConflictException: If trying to update to existing email
        """
        # Remove sensitive fields that shouldn't be updated directly
        update_data.pop("created_at", None)
        update_data.pop("updated_at", None)
        
        # Hash password if provided
        if "password" in update_data:
            update_data["hashed_password"] = hash_password(update_data.pop("password"))
        
        # Convert enums to values
        if "role" in update_data and hasattr(update_data["role"], "value"):
            update_data["role"] = update_data["role"].value
        
        if "status" in update_data and hasattr(update_data["status"], "value"):
            update_data["status"] = update_data["status"].value
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow()
        
        try:
            result = await user_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            if result.matched_count == 0:
                raise NotFoundException("User not found")
            
            # Fetch updated user
            return await UserService.get_user_by_id(user_collection, user_id)
            
        except NotFoundException:
            raise
        except Exception as e:
            if "duplicate key" in str(e).lower():
                raise ConflictException("Email already exists")
            raise
    
    @staticmethod
    async def delete_user(user_collection, user_id: str) -> bool:
        """
        Delete (deactivate) a user.
        
        Args:
            user_collection: MongoDB collection for users
            user_id: User's ObjectId as string
            
        Returns:
            True if successful
            
        Raises:
            NotFoundException: If user not found
        """
        try:
            result = await user_collection.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$set": {
                        "status": UserStatus.INACTIVE.value,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            if result.matched_count == 0:
                raise NotFoundException("User not found")
            
            return True
            
        except NotFoundException:
            raise
        except Exception:
            return False
