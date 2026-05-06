"""
Financial Record database model.
Defines the structure and indexes for financial record documents in MongoDB.
"""
from datetime import datetime
from typing import Optional
from enum import Enum


class RecordType(str, Enum):
    """Transaction type enumeration."""
    INCOME = "income"
    EXPENSE = "expense"


class RecordCategory(str, Enum):
    """Common expense/income categories."""
    # Income categories
    SALARY = "salary"
    FREELANCE = "freelance"
    INVESTMENT = "investment"
    OTHER_INCOME = "other_income"
    
    # Expense categories
    FOOD = "food"
    TRANSPORT = "transport"
    UTILITIES = "utilities"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    RENT = "rent"
    OTHER_EXPENSE = "other_expense"


class FinancialRecordModel:
    """
    Financial Record model representing transaction documents in MongoDB.
    
    Fields:
        id: Unique identifier (ObjectId)
        userId: Reference to user who owns this record
        amount: Transaction amount (always positive)
        type: Transaction type (income/expense)
        category: Category of the transaction
        date: Transaction date
        notes: Optional description or notes
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """
    
    collection_name = "financial_records"
    
    def __init__(
        self,
        userId: str,
        amount: float,
        type: RecordType,
        category: RecordCategory,
        date: datetime,
        notes: Optional[str] = None,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.userId = userId
        self.amount = amount
        self.type = type
        self.category = category
        self.date = date
        self.notes = notes
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for database insertion."""
        return {
            "userId": self.userId,
            "amount": self.amount,
            "type": self.type.value if isinstance(self.type, RecordType) else self.type,
            "category": self.category.value if isinstance(self.category, RecordCategory) else self.category,
            "date": self.date,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "FinancialRecordModel":
        """Create model instance from dictionary."""
        return cls(
            id=str(data.get("_id")),
            userId=data.get("userId"),
            amount=data.get("amount"),
            type=data.get("type"),
            category=data.get("category"),
            date=data.get("date"),
            notes=data.get("notes"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )
