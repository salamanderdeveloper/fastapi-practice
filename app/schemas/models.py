"""
SQLModel Data Models & Schemas
==============================
Combines SQLAlchemy ORM (for database tables) with Pydantic (for API validation & serialization).

Pattern used:
- Base: Shared attributes and validation rules
- Table Model (table=True): Represents the SQL table stored in SQLite/Postgres
- Create/Update: Schemas for validating incoming request JSON
- Response: Schemas for shaping outgoing JSON (never exposing secrets like hashed_password)
"""

from typing import List, Optional
from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel

# =============================================================================
# 1. USER MODELS (Authentication & Accounts)
# =============================================================================

class UserBase(SQLModel):
    """Fields common to all User schemas."""
    email: EmailStr = Field(unique=True, index=True, description="Unique user email address")
    is_active: bool = Field(default=True)

class User(UserBase, table=True):
    """Actual SQL table for users. Stored in database."""
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str = Field(description="Secure bcrypt hash of the password")

    # Relationship: 1 User -> Many Items (back_populates links to Item.owner)
    items: List["Item"] = Relationship(back_populates="owner")

class UserCreate(SQLModel):
    """Schema for user registration payload."""
    email: EmailStr
    password: str = Field(min_length=6, max_length=100, description="Password must be at least 6 characters")

class UserResponse(UserBase):
    """Schema returned to client. Notice: hashed_password is NOT included here!"""
    id: int

class Token(SQLModel):
    """Schema returned upon successful login."""
    access_token: str
    token_type: str = "bearer"


# =============================================================================
# 2. CATEGORY MODELS (One-to-Many with Items)
# =============================================================================

class CategoryBase(SQLModel):
    """Fields common to all Category schemas."""
    name: str = Field(min_length=1, max_length=50, index=True, description="Category name (e.g., Electronics)")
    description: Optional[str] = Field(default=None, max_length=200)

class Category(CategoryBase, table=True):
    """Actual SQL table for categories."""
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # Relationship: 1 Category -> Many Items
    items: List["Item"] = Relationship(back_populates="category")

class CategoryCreate(CategoryBase):
    """Schema for creating a category."""
    pass

class CategoryUpdate(SQLModel):
    """Schema for partially updating a category (all fields optional)."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, max_length=200)

class CategoryResponse(CategoryBase):
    """Standard category response schema."""
    id: int


# =============================================================================
# 3. ITEM MODELS (Belongs to User & Category)
# =============================================================================

class ItemBase(SQLModel):
    """Fields common to all Item schemas."""
    title: str = Field(min_length=1, max_length=100, index=True, description="Name or title of the item")
    description: Optional[str] = Field(default=None, max_length=300, description="Detailed item description")
    price: float = Field(gt=0, description="Item price (must be greater than 0)")
    is_active: bool = Field(default=True, description="Active status of the item")
    category_id: Optional[int] = Field(default=None, foreign_key="category.id", description="ID of parent category")

class Item(ItemBase, table=True):
    """Actual SQL table for items."""
    id: Optional[int] = Field(default=None, primary_key=True)
    owner_id: Optional[int] = Field(default=None, foreign_key="user.id", description="User who owns this item")

    # SQLModel Relationships for automatic object joining
    category: Optional[Category] = Relationship(back_populates="items")
    owner: Optional[User] = Relationship(back_populates="items")

class ItemCreate(ItemBase):
    """Schema for creating an item (client provides ItemBase fields)."""
    pass

class ItemUpdate(SQLModel):
    """Schema for partially updating an item (all fields optional)."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=300)
    price: Optional[float] = Field(default=None, gt=0)
    is_active: Optional[bool] = None
    category_id: Optional[int] = None

class ItemResponse(ItemBase):
    """Standard item response schema including its database ID and owner ID."""
    id: int
    owner_id: Optional[int] = None


# =============================================================================
# 4. NESTED RELATIONAL RESPONSES
# =============================================================================

class CategoryWithItemsResponse(CategoryResponse):
    """Returns category details along with a nested list of all its items."""
    items: List[ItemResponse] = []

class ItemWithDetailsResponse(ItemResponse):
    """Returns item details along with parent category and owner objects."""
    category: Optional[CategoryResponse] = None
    owner: Optional[UserResponse] = None
