"""
Financial Record routes for CRUD operations.
Handles HTTP endpoints for record management with proper RBAC enforcement.
"""
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional

from app.schemas.record import RecordCreate, RecordUpdate, RecordFilter, RecordType, RecordCategory
from app.controllers.record_controller import RecordController
from app.dependencies import (
    get_collections,
    get_current_user,
    require_analyst_or_admin,
    CurrentUser
)

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.get("")
async def get_records(
    type: Optional[RecordType] = None,
    category: Optional[RecordCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get financial records with filtering and pagination.
    
    **Query Parameters:**
    - type: Filter by type (income/expense)
    - category: Filter by category
    - start_date: Filter from date (ISO format)
    - end_date: Filter to date (ISO format)
    - page: Page number (default: 1)
    - limit: Items per page (default: 20, max: 100)
    
    **Response:**
    - Paginated list of user's records
    """
    filters = RecordFilter(
        type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        page=page,
        limit=limit
    )
    
    return await RecordController.get_records(
        collections["records"],
        user_id=current_user.id,
        filters=filters
    )


@router.get("/all")
async def get_all_records(
    type: Optional[RecordType] = None,
    category: Optional[RecordCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: CurrentUser = Depends(require_analyst_or_admin),
    collections: dict = Depends(get_collections)
):
    """
    Get all records across all users (analysts and admins only).
    
    **Query Parameters:**
    - type: Filter by type (income/expense)
    - category: Filter by category
    - start_date: Filter from date (ISO format)
    - end_date: Filter to date (ISO format)
    - page: Page number (default: 1)
    - limit: Items per page (default: 20, max: 100)
    
    **Access Control:**
    - Enforced via `require_analyst_or_admin` dependency
    - Viewers cannot access this endpoint
    
    **Response:**
    - Paginated list of all records (or filtered)
    """
    filters = RecordFilter(
        type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        page=page,
        limit=limit
    )
    
    return await RecordController.get_all_records_for_role(
        collections["records"],
        user_id=current_user.id,
        role=current_user.role,
        filters=filters
    )


@router.get("/{record_id}")
async def get_record(
    record_id: str,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Get a single financial record by ID.
    
    **Path Parameters:**
    - record_id: Record's ObjectId
    
    **Response:**
    - Record details
    
    **Access Control:**
    - Owner can view their own record
    - Analyst/Admin can view any record (handled in controller)
    """
    return await RecordController.get_record_by_id(
        collections["records"],
        record_id,
        user_id=current_user.id,
        role=current_user.role
    )


@router.post("")
async def create_record(
    record_data: RecordCreate,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Create a new financial record.
    
    **Request:**
    - amount: Transaction amount (> 0)
    - type: Type (income/expense)
    - category: Category (salary/food/transport/etc.)
    - date: Transaction date (ISO format)
    - notes: Optional notes (max 500 chars)
    
    **Response:**
    - Created record details
    """
    return await RecordController.create_record(
        collections["records"],
        user_id=current_user.id,
        record_data=record_data
    )


@router.put("/{record_id}")
async def update_record(
    record_id: str,
    record_data: RecordUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Update an existing financial record.
    
    **Path Parameters:**
    - record_id: Record's ObjectId
    
    **Request (all optional):**
    - amount: New amount
    - type: New type
    - category: New category
    - date: New date
    - notes: New notes
    
    **Response:**
    - Updated record details
    
    **Access Control:**
    - Owner can update their own record
    - Analyst/Admin can update any record (handled in controller)
    """
    return await RecordController.update_record(
        collections["records"],
        record_id,
        user_id=current_user.id,
        role=current_user.role,
        record_data=record_data
    )


@router.delete("/{record_id}")
async def delete_record(
    record_id: str,
    current_user: CurrentUser = Depends(get_current_user),
    collections: dict = Depends(get_collections)
):
    """
    Delete a financial record.
    
    **Path Parameters:**
    - record_id: Record's ObjectId
    
    **Response:**
    - Success message
    
    **Access Control:**
    - Owner can delete their own record
    - Analyst/Admin can delete any record (handled in controller)
    """
    return await RecordController.delete_record(
        collections["records"],
        record_id,
        user_id=current_user.id,
        role=current_user.role
    )
