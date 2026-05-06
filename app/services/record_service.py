"""
Financial Record service handling CRUD operations and business logic.
All record-related database operations go through this service.
"""
from datetime import datetime
from typing import List, Optional
from bson import ObjectId

from app.models.record import RecordType
from app.utils.exceptions import NotFoundException


class RecordService:
    """Service class for financial record business logic."""
    
    @staticmethod
    async def create_record(
        record_collection,
        user_id: str,
        amount: float,
        record_type: RecordType,
        category: str,
        date: datetime,
        notes: Optional[str] = None
    ) -> dict:
        """
        Create a new financial record.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user creating the record
            amount: Transaction amount
            record_type: Type (income/expense)
            category: Category of the transaction
            date: Transaction date
            notes: Optional notes
            
        Returns:
            Created record data
        """
        # Create record document
        record_doc = {
            "userId": user_id,
            "amount": amount,
            "type": record_type.value if hasattr(record_type, "value") else record_type,
            "category": category.value if hasattr(category, "value") else category,
            "date": date,
            "notes": notes,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Insert into database
        result = await record_collection.insert_one(record_doc)
        
        # Return created record
        return {
            "id": str(result.inserted_id),
            "userId": user_id,
            "amount": amount,
            "type": record_doc["type"],
            "category": record_doc["category"],
            "date": date,
            "notes": notes,
            "created_at": record_doc["created_at"],
            "updated_at": record_doc["updated_at"]
        }
    
    @staticmethod
    async def get_record_by_id(
        record_collection,
        record_id: str,
        user_id: Optional[str] = None
    ) -> Optional[dict]:
        """
        Get record by ID with optional user ownership check.
        
        Args:
            record_collection: MongoDB collection for records
            record_id: Record's ObjectId as string
            user_id: Optional user ID for ownership validation
            
        Returns:
            Record data if found, None otherwise
        """
        try:
            query = {"_id": ObjectId(record_id)}
            
            # If user_id provided, ensure ownership
            if user_id:
                query["userId"] = user_id
            
            record = await record_collection.find_one(query)
            
            if not record:
                return None
            
            return {
                "id": str(record["_id"]),
                "userId": record["userId"],
                "amount": record["amount"],
                "type": record["type"],
                "category": record["category"],
                "date": record["date"],
                "notes": record.get("notes"),
                "created_at": record["created_at"],
                "updated_at": record["updated_at"]
            }
        except Exception:
            return None
    
    @staticmethod
    async def get_records(
        record_collection,
        user_id: str,
        filters: dict,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[dict], int]:
        """
        Get records with filtering and pagination.
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            filters: Dictionary of filter criteria
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (records list, total count)
        """
        # Build query
        query = {"userId": user_id}
        
        # Add type filter
        if filters.get("type"):
            query["type"] = filters["type"].value if hasattr(filters["type"], "value") else filters["type"]
        
        # Add category filter
        if filters.get("category"):
            query["category"] = filters["category"].value if hasattr(filters["category"], "value") else filters["category"]
        
        # Add date range filter
        if filters.get("start_date") or filters.get("end_date"):
            query["date"] = {}
            if filters.get("start_date"):
                query["date"]["$gte"] = filters["start_date"]
            if filters.get("end_date"):
                query["date"]["$lte"] = filters["end_date"]
        
        # Get total count
        total = await record_collection.count_documents(query)
        
        # Get paginated records
        cursor = record_collection.find(query).skip(skip).limit(limit).sort("date", -1)
        records = []
        
        async for record in cursor:
            records.append({
                "id": str(record["_id"]),
                "userId": record["userId"],
                "amount": record["amount"],
                "type": record["type"],
                "category": record["category"],
                "date": record["date"],
                "notes": record.get("notes"),
                "created_at": record["created_at"],
                "updated_at": record["updated_at"]
            })
        
        return records, total
    
    @staticmethod
    async def update_record(
        record_collection,
        record_id: str,
        user_id: str,
        update_data: dict
    ) -> Optional[dict]:
        """
        Update a record with ownership validation.
        
        Args:
            record_collection: MongoDB collection for records
            record_id: Record's ObjectId as string
            user_id: ID of the user (owner)
            update_data: Dictionary of fields to update
            
        Returns:
            Updated record data if successful, None otherwise
            
        Raises:
            NotFoundException: If record not found or not owned by user
        """
        # Remove timestamps that shouldn't be updated directly
        update_data.pop("created_at", None)
        update_data.pop("updated_at", None)
        
        # Convert enums to values
        if "type" in update_data and hasattr(update_data["type"], "value"):
            update_data["type"] = update_data["type"].value
        
        if "category" in update_data and hasattr(update_data["category"], "value"):
            update_data["category"] = update_data["category"].value
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow()
        
        try:
            result = await record_collection.update_one(
                {"_id": ObjectId(record_id), "userId": user_id},
                {"$set": update_data}
            )
            
            if result.matched_count == 0:
                raise NotFoundException("Record not found or unauthorized")
            
            # Fetch updated record
            return await RecordService.get_record_by_id(record_collection, record_id, user_id)
            
        except NotFoundException:
            raise
        except Exception:
            return None
    
    @staticmethod
    async def delete_record(
        record_collection,
        record_id: str,
        user_id: str
    ) -> bool:
        """
        Delete a record with ownership validation.
        
        Args:
            record_collection: MongoDB collection for records
            record_id: Record's ObjectId as string
            user_id: ID of the user (owner)
            
        Returns:
            True if successful
            
        Raises:
            NotFoundException: If record not found or not owned by user
        """
        try:
            result = await record_collection.delete_one(
                {"_id": ObjectId(record_id), "userId": user_id}
            )
            
            if result.deleted_count == 0:
                raise NotFoundException("Record not found or unauthorized")
            
            return True
            
        except NotFoundException:
            raise
        except Exception:
            return False
    
    @staticmethod
    async def get_all_records_for_role(
        record_collection,
        user_id: str,
        role: str,
        filters: dict,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[dict], int]:
        """
        Get records based on user role (for analysts/admins).
        
        Args:
            record_collection: MongoDB collection for records
            user_id: ID of the user
            role: User's role
            filters: Dictionary of filter criteria
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (records list, total count)
        """
        # Admins and analysts can view all records
        if role in ["admin", "analyst"]:
            query = {}
            
            # Apply filters
            if filters.get("type"):
                query["type"] = filters["type"].value if hasattr(filters["type"], "value") else filters["type"]
            
            if filters.get("category"):
                query["category"] = filters["category"].value if hasattr(filters["category"], "value") else filters["category"]
            
            if filters.get("start_date") or filters.get("end_date"):
                query["date"] = {}
                if filters.get("start_date"):
                    query["date"]["$gte"] = filters["start_date"]
                if filters.get("end_date"):
                    query["date"]["$lte"] = filters["end_date"]
        else:
            # Viewers can only see their own records
            return await RecordService.get_records(
                record_collection, user_id, filters, skip, limit
            )
        
        # Get total count
        total = await record_collection.count_documents(query)
        
        # Get paginated records
        cursor = record_collection.find(query).skip(skip).limit(limit).sort("date", -1)
        records = []
        
        async for record in cursor:
            records.append({
                "id": str(record["_id"]),
                "userId": str(record["userId"]),
                "amount": record["amount"],
                "type": record["type"],
                "category": record["category"],
                "date": record["date"],
                "notes": record.get("notes"),
                "created_at": record["created_at"],
                "updated_at": record["updated_at"]
            })
        
        return records, total
