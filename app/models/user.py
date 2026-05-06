"""
User database model.
Defines the structure and indexes for user documents in MongoDB.
"""
from datetime import datetime
from typing import Optional
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration for RBAC."""
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


class UserStatus(str, Enum):
    """User status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"


class UserModel:
    """
    User model representing the structure of user documents in MongoDB.
    
    Fields:
        id: Unique identifier (ObjectId)
        name: User's full name
        email: Unique email address (used for login)
        hashed_password: Bcrypt hashed password
        role: User role (viewer/analyst/admin)
        status: Account status (active/inactive)
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    
    collection_name = "users"
    
    def __init__(
        self,
        name: str,
        email: str,
        hashed_password: str,
        role: UserRole = UserRole.VIEWER,
        status: UserStatus = UserStatus.ACTIVE,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.email = email.lower()
        self.hashed_password = hashed_password
        self.role = role
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for database insertion."""
        return {
            "name": self.name,
            "email": self.email,
            "hashed_password": self.hashed_password,
            "role": self.role.value if isinstance(self.role, UserRole) else self.role,
            "status": self.status.value if isinstance(self.status, UserStatus) else self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "UserModel":
        """Create model instance from dictionary."""
        return cls(
            id=str(data.get("_id")),
            name=data.get("name"),
            email=data.get("email"),
            hashed_password=data.get("hashed_password"),
            role=data.get("role"),
            status=data.get("status"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )
    
    def is_active(self) -> bool:
        """Check if user account is active."""
        return self.status == UserStatus.ACTIVE
    
    def has_role(self, roles: list) -> bool:
        """Check if user has any of the specified roles."""
        return self.role in roles
