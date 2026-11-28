"""
Items CRUD Router
=================
Handles CRUD endpoints for items, including category filtering and owner permission checks.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from app.core.database import get_session
from app.core.deps import get_current_user
from app.schemas.models import (
    Category,
    Item,
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemWithDetailsResponse,
    User,
)

router = APIRouter(
    prefix="/items",
    tags=["Items"]
)

# -----------------------------------------------------------------------------
# 1. CREATE: Protected (Only authenticated users can create items)
# -----------------------------------------------------------------------------
@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new item owned by the logged-in user"
)
def create_item(
    payload: ItemCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # If a category_id is provided, verify the parent category exists
    if payload.category_id is not None:
        category = session.get(Category, payload.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {payload.category_id} does not exist"
            )

    db_item = Item.model_validate(payload)
    db_item.owner_id = current_user.id  # Automatically assign ownership to logged-in user
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

# -----------------------------------------------------------------------------
# 2. LIST: Public (anyone can read items with pagination & filters)
# -----------------------------------------------------------------------------
@router.get(
    "",
    response_model=List[ItemResponse],
    summary="List items from the database"
)
def list_items(
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    category_id: Optional[int] = Query(None, description="Filter items by category ID"),
    active_only: Optional[bool] = Query(None, description="Filter items by active status"),
    session: Session = Depends(get_session)
):
    query = select(Item)
    if category_id is not None:
        query = query.where(Item.category_id == category_id)
    if active_only is not None:
        query = query.where(Item.is_active == active_only)
    query = query.offset(skip).limit(limit)
    return session.exec(query).all()

# -----------------------------------------------------------------------------
# 3. GET ONE: Public (includes parent category and owner information)
# -----------------------------------------------------------------------------
@router.get(
    "/{item_id}",
    response_model=ItemWithDetailsResponse,
    summary="Get item by ID with parent category and owner details"
)
def get_item(
    item_id: int,
    session: Session = Depends(get_session)
):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found"
        )
    return item

# -----------------------------------------------------------------------------
# 4. UPDATE: Protected (Users can only update their own items)
# -----------------------------------------------------------------------------
@router.patch(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Partially update an item (owner only)"
)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found"
        )
    
    # Ownership Authorization Check
    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to update this item."
        )

    if payload.category_id is not None:
        category = session.get(Category, payload.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {payload.category_id} does not exist"
            )

    update_data = payload.model_dump(exclude_unset=True)
    item.sqlmodel_update(update_data)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item

# -----------------------------------------------------------------------------
# 5. DELETE: Protected (Users can only delete their own items)
# -----------------------------------------------------------------------------
@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an item (owner only)"
)
def delete_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found"
        )
    
    # Ownership Authorization Check
    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to delete this item."
        )

    session.delete(item)
    session.commit()
    return None
