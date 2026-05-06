"""
Pydantic schemas for dashboard analytics responses.
Defines response formats for aggregated financial data.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DashboardSummary(BaseModel):
    """Schema for dashboard summary with totals."""
    totalIncome: float = Field(..., ge=0)
    totalExpenses: float = Field(..., ge=0)
    netBalance: float
    currency: str = "USD"
    period: Optional[dict] = None


class CategoryTotal(BaseModel):
    """Schema for category-wise breakdown."""
    category: str
    amount: float
    type: str
    percentage: float = Field(..., ge=0, le=100)


class CategoryBreakdown(BaseModel):
    """Schema for complete category breakdown response."""
    categories: List[CategoryTotal]
    totalAmount: float
    type: str  # 'income' or 'expense'


class MonthlyTrend(BaseModel):
    """Schema for monthly trend data point."""
    month: str  # Format: YYYY-MM
    income: float = 0.0
    expenses: float = 0.0
    net: float


class MonthlyTrendsResponse(BaseModel):
    """Schema for monthly trends response."""
    trends: List[MonthlyTrend]
    averageIncome: float
    averageExpenses: float


class RecentTransaction(BaseModel):
    """Schema for recent transaction display."""
    id: str
    amount: float
    type: str
    category: str
    date: datetime
    notes: Optional[str] = None


class RecentTransactionsResponse(BaseModel):
    """Schema for recent transactions list."""
    transactions: List[RecentTransaction]
    limit: int
