"""
Dashboard controller handling HTTP requests and responses for analytics.
Thin layer that delegates business logic to dashboard_service.
"""
from datetime import datetime
from typing import Optional

from app.services.dashboard_service import DashboardService
from app.core.responses import format_success_response


class DashboardController:
    """Controller for dashboard analytics endpoints."""
    
    @staticmethod
    async def get_summary(
        record_collection,
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Handle dashboard summary request.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Dashboard summary with totals
        """
        summary = await DashboardService.get_summary(
            record_collection,
            user_id,
            start_date,
            end_date
        )
        
        return format_success_response(
            data=summary,
            message="Dashboard summary retrieved successfully"
        )
    
    @staticmethod
    async def get_category_breakdown(
        record_collection,
        user_id: str,
        record_type: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Handle category breakdown request.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            record_type: Type ('income' or 'expense')
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Category-wise breakdown
        """
        breakdown = await DashboardService.get_category_breakdown(
            record_collection,
            user_id,
            record_type,
            start_date,
            end_date
        )
        
        return format_success_response(
            data=breakdown,
            message="Category breakdown retrieved successfully"
        )
    
    @staticmethod
    async def get_monthly_trends(
        record_collection,
        user_id: str,
        months: int = 6
    ) -> dict:
        """
        Handle monthly trends request.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            months: Number of months to include
            
        Returns:
            Monthly trend data
        """
        trends = await DashboardService.get_monthly_trends(
            record_collection,
            user_id,
            months
        )
        
        return format_success_response(
            data=trends,
            message="Monthly trends retrieved successfully"
        )
    
    @staticmethod
    async def get_recent_transactions(
        record_collection,
        user_id: str,
        limit: int = 10
    ) -> dict:
        """
        Handle recent transactions request.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            limit: Maximum number of transactions
            
        Returns:
            List of recent transactions
        """
        transactions = await DashboardService.get_recent_transactions(
            record_collection,
            user_id,
            limit
        )
        
        return format_success_response(
            data=transactions,
            message="Recent transactions retrieved successfully"
        )
    
    @staticmethod
    async def get_admin_dashboard(
        record_collection,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Handle admin dashboard request (platform-wide stats).
        
        Args:
            record_collection: MongoDB records collection
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Platform-wide statistics
        """
        stats = await DashboardService.get_admin_dashboard(
            record_collection,
            start_date,
            end_date
        )
        
        return format_success_response(
            data=stats,
            message="Admin dashboard retrieved successfully"
        )
