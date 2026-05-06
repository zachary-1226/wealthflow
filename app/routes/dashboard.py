"""
Dashboard routes for analytics and financial insights.
Handles HTTP endpoints for dashboard data retrieval with proper RBAC.
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional

from app.controllers.dashboard_controller import DashboardController
from app.dependencies import get_collections, get_current_user, require_admin, CurrentUser
from app.models.record import RecordType

router = APIRouter(prefix="/dashboard", tags=["Dashboard Analytics"])


@router.get("/summary")
async def get_dashboard_summary(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get dashboard summary with total income, expenses, and net balance.
    
    **Query Parameters:**
    - start_date: Filter from date (optional, ISO format)
    - end_date: Filter to date (optional, ISO format)
    
    **Response:**
    - totalIncome: Total income amount
    - totalExpenses: Total expenses amount
    - netBalance: Net balance (income - expenses)
    - currency: Currency code (USD)
    - period: Date range applied
    
    **Access Control:**
    - All authenticated users can view their own dashboard
    """
    return await DashboardController.get_summary(
        collections["records"],
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/categories")
async def get_category_breakdown(
    type: RecordType = Query(..., description="Type: income or expense"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get category-wise breakdown for income or expenses.
    
    **Query Parameters:**
    - type: Type of records (income/expense)
    - start_date: Filter from date (optional, ISO format)
    - end_date: Filter to date (optional, ISO format)
    
    **Response:**
    - categories: List of categories with amounts and percentages
    - totalAmount: Total amount for the type
    - type: The queried type
    
    **Access Control:**
    - All authenticated users can view their own breakdown
    """
    return await DashboardController.get_category_breakdown(
        collections["records"],
        user_id=current_user.id,
        record_type=type.value,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/trends")
async def get_monthly_trends(
    months: int = Query(6, ge=1, le=24, description="Number of months (1-24)"),
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get monthly income/expense trends.
    
    **Query Parameters:**
    - months: Number of months to include (default: 6, max: 24)
    
    **Response:**
    - trends: List of monthly data points
    - averageIncome: Average monthly income
    - averageExpenses: Average monthly expenses
    
    **Access Control:**
    - All authenticated users can view their own trends
    """
    return await DashboardController.get_monthly_trends(
        collections["records"],
        user_id=current_user.id,
        months=months
    )


@router.get("/recent")
async def get_recent_transactions(
    limit: int = Query(10, ge=1, le=50, description="Number of transactions (1-50)"),
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get recent transactions.
    
    **Query Parameters:**
    - limit: Maximum number of transactions (default: 10, max: 50)
    
    **Response:**
    - transactions: List of recent transactions
    - limit: Number of transactions returned
    
    **Access Control:**
    - All authenticated users can view their own recent transactions
    """
    return await DashboardController.get_recent_transactions(
        collections["records"],
        user_id=current_user.id,
        limit=limit
    )


@router.get("/admin/stats")
async def get_admin_dashboard(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: CurrentUser = Depends(require_admin),
    collections: dict = Depends(get_collections)
):
    """
    Get platform-wide statistics (admin only).
    
    **Query Parameters:**
    - start_date: Filter from date (optional, ISO format)
    - end_date: Filter to date (optional, ISO format)
    
    **Response:**
    - totalIncome: Platform-wide total income
    - totalExpenses: Platform-wide total expenses
    - netBalance: Platform-wide net balance
    - totalRecords: Total number of records
    - activeUsers: Number of active users
    - currency: Currency code (USD)
    
    **Access Control:**
    - Admin only endpoint
    """
    return await DashboardController.get_admin_dashboard(
        collections["records"],
        start_date=start_date,
        end_date=end_date
    )
