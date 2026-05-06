"""
FastAPI dependencies for database connections, authentication, and RBAC.
Provides reusable dependency injection functions for clean separation of concerns.
"""
from typing import Optional, List
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from pydantic import BaseModel

from app.config import settings
from app.utils.exceptions import UnauthorizedException, ForbiddenException
from app.utils.security import decode_access_token


# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login", auto_error=False)


class CurrentUser(BaseModel):
    """Typed model for current authenticated user."""
    id: str
    email: str
    name: str
    role: str


class Database:
    """Database connection manager using Motor (async MongoDB driver)."""
    
    client: AsyncIOMotorClient = None
    database = None
    
    @classmethod
    def connect(cls, uri: str, db_name: str):
        """Initialize database connection."""
        cls.client = AsyncIOMotorClient(uri)
        cls.database = cls.client[db_name]
    
    @classmethod
    def get_database(cls):
        """Get database instance."""
        return cls.database
    
    @classmethod
    async def close(cls):
        """Close database connection."""
        if cls.client:
            cls.client.close()


def get_db():
    """
    Dependency to get database instance.
    Can be used in route handlers.
    """
    return Database.get_database()


async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db = Depends(get_db)
) -> CurrentUser:
    """
    Dependency to get current authenticated user from JWT token.
    Validates token, fetches user from DB, and checks account status.
    
    Returns:
        CurrentUser: Typed user object with id, email, name, role
        
    Raises:
        UnauthorizedException: If token is invalid, expired, or user not found
    """
    if not token:
        raise UnauthorizedException("Authentication required")
    
    # Decode and verify token
    payload = decode_access_token(token)
    if not payload:
        raise UnauthorizedException("Invalid or expired token")
    
    # Extract user ID from token subject
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload")
    
    try:
        # Fetch user from database
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        
        if not user:
            raise UnauthorizedException("User not found")
        
        # Verify account is active
        if user.get("status") != "active":
            raise UnauthorizedException("User account is inactive")
        
        # Return typed user object
        return CurrentUser(
            id=str(user["_id"]),
            email=user["email"],
            name=user["name"],
            role=user["role"]
        )
        
    except UnauthorizedException:
        raise
    except Exception:
        raise UnauthorizedException("Authentication failed")


def require_role(*allowed_roles: str):
    """
    Dependency factory for Role-Based Access Control (RBAC).
    Creates a dependency that enforces role-based permissions.
    
    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(current_user: CurrentUser = Depends(require_role("admin"))):
            pass
        
        @router.get("/multi-role")
        async def multi_role_endpoint(current_user: CurrentUser = Depends(require_role("admin", "analyst"))):
            pass
    
    Args:
        *allowed_roles: Variable number of roles that are permitted access
        
    Returns:
        Async dependency function that validates user role
        
    Raises:
        ForbiddenException: If user's role is not in allowed_roles
    """
    async def role_checker(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if current_user.role not in allowed_roles:
            raise ForbiddenException(
                f"Insufficient permissions. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    
    return role_checker


# Pre-configured role checkers for common access patterns
require_admin = require_role("admin")
require_analyst_or_admin = require_role("admin", "analyst")


async def get_collections(db = Depends(get_db)) -> dict:
    """
    Dependency to get commonly used collections.
    
    Returns:
        Dictionary with collection instances
    """
    return {
        "users": db.users,
        "records": db.financial_records
    }
