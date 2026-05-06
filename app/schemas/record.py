"""
Pydantic schemas for financial record request/response validation.
Defines strict validation rules for record CRUD operations.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator

from app.models.record import RecordType, RecordCategory
from app.utils.validators import Validators


class RecordBase(BaseModel):
    """Base record schema with common fields."""
    amount: float = Field(..., gt=0)
    type: RecordType
    category: RecordCategory
    date: datetime
    notes: Optional[str] = Field(None, max_length=500)
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v):
        return Validators.validate_positive_amount(v)
    
    @field_validator('notes')
    @classmethod
    def validate_notes(cls, v):
        if v is not None:
            return Validators.validate_string_length(v, min_length=1, max_length=500)
        return v


class RecordCreate(RecordBase):
    """Schema for creating a new financial record."""
    pass


class RecordUpdate(BaseModel):
    """Schema for updating a financial record."""
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[RecordCategory] = None
    date: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=500)
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v):
        if v is not None:
            return Validators.validate_positive_amount(v)
        return v
    
    @field_validator('notes')
    @classmethod
    def validate_notes(cls, v):
        if v is not None:
            return Validators.validate_string_length(v, min_length=1, max_length=500)
        return v


class RecordResponse(BaseModel):
    """Schema for financial record response data."""
    id: str
    userId: str
    amount: float
    type: RecordType
    category: RecordCategory
    date: datetime
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class RecordFilter(BaseModel):
    """Schema for filtering financial records."""
    type: Optional[RecordType] = None
    category: Optional[RecordCategory] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)
    
    @property
    def skip(self) -> int:
        """Calculate skip value for pagination."""
        return (self.page - 1) * self.limit
