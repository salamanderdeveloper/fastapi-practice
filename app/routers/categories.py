from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from app.core.database import get_session
from app.schemas import (
    Category,
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryWithItemsResponse,
)

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category"
)
def create_category(
    payload: CategoryCreate,
    session: Session = Depends(get_session)
):
    category = Category.model_validate(payload)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category

@router.get(
    "",
    response_model=List[CategoryResponse],
    summary="List all categories"
)
def list_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    session: Session = Depends(get_session)
):
    query = select(Category).offset(skip).limit(limit)
    return session.exec(query).all()

@router.get(
    "/{category_id}",
    response_model=CategoryWithItemsResponse,
    summary="Get category by ID with its nested items"
)
def get_category(
    category_id: int,
    session: Session = Depends(get_session)
):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    return category

@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Update category"
)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    session: Session = Depends(get_session)
):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    
    update_data = payload.model_dump(exclude_unset=True)
    category.sqlmodel_update(update_data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category

@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete category"
)
def delete_category(
    category_id: int,
    session: Session = Depends(get_session)
):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    session.delete(category)
    session.commit()
    return None
