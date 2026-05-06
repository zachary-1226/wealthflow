"""
Dashboard service handling aggregation queries and analytics.
Provides business logic for financial data analysis.
"""
from datetime import datetime, timedelta
from typing import List, Optional
from bson import ObjectId

from app.models.record import RecordType


class DashboardService:
    """Service class for dashboard analytics business logic."""
    
    @staticmethod
    async def get_summary(
        record_collection,
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Get dashboard summary with total income, expenses, and net balance.
        Uses MongoDB aggregation pipeline for efficient database-level computation.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering
            
        Returns:
            Dictionary with totals and balance
        """
        # Build match stage
        match_stage = {"userId": user_id}
        
        # Add date range if provided
        if start_date or end_date:
            match_stage["date"] = {}
            if start_date:
                match_stage["date"]["$gte"] = start_date
            if end_date:
                match_stage["date"]["$lte"] = end_date
        
        # Optimized aggregation: single pipeline with conditional sum
        pipeline = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": None,
                    "totalIncome": {
                        "$sum": {
                            "$cond": [{"$eq": ["$type", "income"]}, "$amount", 0]
                        }
                    },
                    "totalExpenses": {
                        "$sum": {
                            "$cond": [{"$eq": ["$type", "expense"]}, "$amount", 0]
                        }
                    }
                }
            }
        ]
        
        cursor = record_collection.aggregate(pipeline)
        result = await cursor.to_list(length=1)
        
        # Handle empty result (no records)
        if not result:
            return {
                "totalIncome": 0.0,
                "totalExpenses": 0.0,
                "netBalance": 0.0,
                "currency": "USD",
                "period": {
                    "startDate": start_date.isoformat() if start_date else None,
                    "endDate": end_date.isoformat() if end_date else None
                }
            }
        
        data = result[0]
        total_income = data.get("totalIncome", 0.0)
        total_expenses = data.get("totalExpenses", 0.0)
        
        return {
            "totalIncome": round(total_income, 2),
            "totalExpenses": round(total_expenses, 2),
            "netBalance": round(total_income - total_expenses, 2),
            "currency": "USD",
            "period": {
                "startDate": start_date.isoformat() if start_date else None,
                "endDate": end_date.isoformat() if end_date else None
            }
        }
    
    @staticmethod
    async def get_category_breakdown(
        record_collection,
        user_id: str,
        record_type: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Get category-wise breakdown for income or expenses.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            record_type: Type ('income' or 'expense')
            start_date: Optional start date
            end_date: Optional end date
            
        Returns:
            Category breakdown with amounts and percentages
        """
        # Build query
        query = {
            "userId": user_id,
            "type": record_type
        }
        
        # Add date range if provided
        if start_date or end_date:
            query["date"] = {}
            if start_date:
                query["date"]["$gte"] = start_date
            if end_date:
                query["date"]["$lte"] = end_date
        
        # Aggregate by category
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": "$category",
                    "total": {"$sum": "$amount"},
                    "count": {"$sum": 1}
                }
            },
            {"$sort": {"total": -1}}
        ]
        
        cursor = record_collection.aggregate(pipeline)
        results = await cursor.to_list(length=None)
        
        # Calculate total for percentage
        total_amount = sum(result["total"] for result in results)
        
        # Format categories
        categories = []
        for result in results:
            percentage = (result["total"] / total_amount * 100) if total_amount > 0 else 0
            categories.append({
                "category": result["_id"],
                "amount": round(result["total"], 2),
                "type": record_type,
                "percentage": round(percentage, 2)
            })
        
        return {
            "categories": categories,
            "totalAmount": round(total_amount, 2),
            "type": record_type
        }
    
    @staticmethod
    async def get_monthly_trends(
        record_collection,
        user_id: str,
        months: int = 6
    ) -> dict:
        """
        Get monthly income/expense trends.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            months: Number of months to include (default: 6)
            
        Returns:
            Monthly trend data
        """
        # Calculate start date
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=months * 30)
        
        # Build query
        query = {
            "userId": user_id,
            "date": {
                "$gte": start_date,
                "$lte": end_date
            }
        }
        
        # Aggregate by month
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": {
                        "year": {"$year": "$date"},
                        "month": {"$month": "$date"},
                        "type": "$type"
                    },
                    "total": {"$sum": "$amount"}
                }
            },
            {"$sort": {"_id.year": 1, "_id.month": 1}}
        ]
        
        cursor = record_collection.aggregate(pipeline)
        results = await cursor.to_list(length=None)
        
        # Organize data by month
        monthly_data = {}
        for result in results:
            year = result["_id"]["year"]
            month = result["_id"]["month"]
            record_type = result["_id"]["type"]
            amount = result["total"]
            
            # Create month key (YYYY-MM)
            month_key = f"{year}-{str(month).zfill(2)}"
            
            if month_key not in monthly_data:
                monthly_data[month_key] = {"income": 0.0, "expenses": 0.0}
            
            if record_type == "income":
                monthly_data[month_key]["income"] = amount
            else:
                monthly_data[month_key]["expenses"] = amount
        
        # Format trends
        trends = []
        for month_key in sorted(monthly_data.keys()):
            data = monthly_data[month_key]
            trends.append({
                "month": month_key,
                "income": round(data["income"], 2),
                "expenses": round(data["expenses"], 2),
                "net": round(data["income"] - data["expenses"], 2)
            })
        
        # Calculate averages
        total_income = sum(t["income"] for t in trends)
        total_expenses = sum(t["expenses"] for t in trends)
        count = len(trends) if trends else 1
        
        return {
            "trends": trends,
            "averageIncome": round(total_income / count, 2),
            "averageExpenses": round(total_expenses / count, 2)
        }
    
    @staticmethod
    async def get_recent_transactions(
        record_collection,
        user_id: str,
        limit: int = 10
    ) -> dict:
        """
        Get recent transactions.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            limit: Maximum number of transactions to return
            
        Returns:
            List of recent transactions
        """
        # Query and sort
        query = {"userId": user_id}
        cursor = record_collection.find(query).sort("date", -1).limit(limit)
        
        transactions = []
        async for record in cursor:
            transactions.append({
                "id": str(record["_id"]),
                "amount": record["amount"],
                "type": record["type"],
                "category": record["category"],
                "date": record["date"],
                "notes": record.get("notes")
            })
        
        return {
            "transactions": transactions,
            "limit": limit
        }
    
    @staticmethod
    async def get_admin_dashboard(
        record_collection,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """
        Get platform-wide statistics (admin only).
        
        Args:
            record_collection: MongoDB collection for records
            start_date: Optional start date
            end_date: Optional end date
            
        Returns:
            Platform-wide statistics
        """
        # Build query
        query = {}
        
        # Add date range if provided
        if start_date or end_date:
            query["date"] = {}
            if start_date:
                query["date"]["$gte"] = start_date
            if end_date:
                query["date"]["$lte"] = end_date
        
        # Get aggregate stats
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": "$type",
                    "total": {"$sum": "$amount"},
                    "count": {"$sum": 1}
                }
            }
        ]
        
        cursor = record_collection.aggregate(pipeline)
        results = await cursor.to_list(length=None)
        
        # Parse results
        total_income = 0.0
        total_expenses = 0.0
        total_records = 0
        
        for result in results:
            total_records += result["count"]
            if result["_id"] == "income":
                total_income = result["total"]
            elif result["_id"] == "expense":
                total_expenses = result["total"]
        
        # Get unique users count
        unique_users = await record_collection.distinct("userId", query)
        
        return {
            "totalIncome": round(total_income, 2),
            "totalExpenses": round(total_expenses, 2),
            "netBalance": round(total_income - total_expenses, 2),
            "totalRecords": total_records,
            "activeUsers": len(unique_users),
            "currency": "USD"
        }
