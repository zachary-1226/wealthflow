"""
Financial Record controller handling HTTP requests and responses.
Thin layer that delegates business logic to record_service.
"""
from typing import Optional
from datetime import datetime

from app.schemas.record import RecordCreate, RecordUpdate, RecordFilter
from app.services.record_service import RecordService
from app.core.responses import format_success_response, PaginatedResponse


class RecordController:
    """Controller for financial record endpoints."""
    
    @staticmethod
    async def create_record(
        record_collection,
        user_id: str,
        record_data: RecordCreate
    ) -> dict:
        """
        Handle record creation request.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user creating the record
            record_data: Record creation details
            
        Returns:
            Created record data
        """
        record = await RecordService.create_record(
            record_collection,
            user_id=user_id,
            amount=record_data.amount,
            record_type=record_data.type,
            category=record_data.category,
            date=record_data.date,
            notes=record_data.notes
        )
        
        return format_success_response(
            data=record,
            message="Record created successfully"
        )
    
    @staticmethod
    async def get_records(
        record_collection,
        user_id: str,
        filters: RecordFilter
    ) -> dict:
        """
        Handle get records request with filtering.
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            filters: Filter criteria
            
        Returns:
            Paginated list of records
        """
        # Build filter dict
        filter_dict = {
            "type": filters.type,
            "category": filters.category,
            "start_date": filters.start_date,
            "end_date": filters.end_date
        }
        
        # Remove None values
        filter_dict = {k: v for k, v in filter_dict.items() if v is not None}
        
        records, total = await RecordService.get_records(
            record_collection,
            user_id=user_id,
            filters=filter_dict,
            skip=filters.skip,
            limit=filters.limit
        )
        
        response = PaginatedResponse.create(
            data=records,
            total=total,
            page=filters.page,
            limit=filters.limit
        )
        
        return format_success_response(
            data=response.model_dump(),
            message="Records retrieved successfully"
        )
    
    @staticmethod
    async def get_record_by_id(
        record_collection,
        record_id: str,
        user_id: str,
        role: str
    ) -> dict:
        """
        Handle get single record request with RBAC enforcement.
        
        Args:
            record_collection: MongoDB records collection
            record_id: Record's ObjectId
            user_id: ID of the requesting user
            role: User's role (determines access level)
            
        Returns:
            Record data
            
        Raises:
            NotFoundException: If record not found or unauthorized
        """
        # Analysts and admins can view any record
        if role in ["admin", "analyst"]:
            record = await RecordService.get_record_by_id(
                record_collection,
                record_id,
                user_id=None  # No ownership check
            )
        else:
            # Viewers can only view their own records
            record = await RecordService.get_record_by_id(
                record_collection,
                record_id,
                user_id=user_id
            )
        
        if not record:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("Record not found or unauthorized")
        
        return format_success_response(
            data=record,
            message="Record retrieved successfully"
        )
    
    @staticmethod
    async def update_record(
        record_collection,
        record_id: str,
        user_id: str,
        role: str,
        record_data: RecordUpdate
    ) -> dict:
        """
        Handle record update request with RBAC enforcement.
        
        Args:
            record_collection: MongoDB records collection
            record_id: Record's ObjectId
            user_id: ID of the requesting user
            role: User's role (determines access level)
            record_data: Update details
            
        Returns:
            Updated record data
            
        Raises:
            ValidationException: If no fields to update
            NotFoundException: If record not found or unauthorized
        """
        # Convert to dict, excluding None values
        update_dict = record_data.model_dump(exclude_none=True)
        
        if not update_dict:
            from app.utils.exceptions import ValidationException
            raise ValidationException("No fields to update")
        
        # Analysts and admins can update any record
        if role in ["admin", "analyst"]:
            record = await RecordService.update_record(
                record_collection,
                record_id,
                user_id=None,  # No ownership check
                update_data=update_dict
            )
        else:
            # Viewers can only update their own records
            record = await RecordService.update_record(
                record_collection,
                record_id,
                user_id=user_id,
                update_data=update_dict
            )
        
        if not record:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("Record not found or unauthorized")
        
        return format_success_response(
            data=record,
            message="Record updated successfully"
        )
    
    @staticmethod
    async def delete_record(
        record_collection,
        record_id: str,
        user_id: str,
        role: str
    ) -> dict:
        """
        Handle record deletion request with RBAC enforcement.
        
        Args:
            record_collection: MongoDB records collection
            record_id: Record's ObjectId
            user_id: ID of the requesting user
            role: User's role (determines access level)
            
        Returns:
            Success message
            
        Raises:
            NotFoundException: If record not found or unauthorized
        """
        # Analysts and admins can delete any record
        if role in ["admin", "analyst"]:
            success = await RecordService.delete_record(
                record_collection,
                record_id,
                user_id=None  # No ownership check
            )
        else:
            # Viewers can only delete their own records
            success = await RecordService.delete_record(
                record_collection,
                record_id,
                user_id=user_id
            )
        
        if not success:
            from app.utils.exceptions import NotFoundException
            raise NotFoundException("Record not found or unauthorized")
        
        return format_success_response(
            message="Record deleted successfully"
        )
    
    @staticmethod
    async def get_all_records_for_role(
        record_collection,
        user_id: str,
        role: str,
        filters: RecordFilter
    ) -> dict:
        """
        Handle get all records request (for analysts/admins).
        
        Args:
            record_collection: MongoDB records collection
            user_id: ID of the user
            role: User's role
            filters: Filter criteria
            
        Returns:
            Paginated list of records
        """
        # Build filter dict
        filter_dict = {
            "type": filters.type,
            "category": filters.category,
            "start_date": filters.start_date,
            "end_date": filters.end_date
        }
        
        # Remove None values
        filter_dict = {k: v for k, v in filter_dict.items() if v is not None}
        
        records, total = await RecordService.get_all_records_for_role(
            record_collection,
            user_id=user_id,
            role=role,
            filters=filter_dict,
            skip=filters.skip,
            limit=filters.limit
        )
        
        response = PaginatedResponse.create(
            data=records,
            total=total,
            page=filters.page,
            limit=filters.limit
        )
        
        return format_success_response(
            data=response.model_dump(),
            message="Records retrieved successfully"
        )
