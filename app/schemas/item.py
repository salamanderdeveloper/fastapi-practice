from typing import Optional
from sqlmodel import Field, SQLModel

# 1. Base properties shared by all models
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=100, index=True, description="Name or title of the item")
    description: Optional[str] = Field(default=None, max_length=300, description="Detailed item description")
    price: float = Field(gt=0, description="Item price (must be greater than 0)")
    is_active: bool = Field(default=True, description="Active status of the item")

# 2. Database Table Model (table=True creates the SQL table in SQLite/Postgres)
class Item(ItemBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

# 3. Payload expected when creating an item
class ItemCreate(ItemBase):
    pass

# 4. Payload expected when partially updating an item
class ItemUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=300)
    price: Optional[float] = Field(default=None, gt=0)
    is_active: Optional[bool] = None

# 5. Schema returned to clients (guarantees id is an int, not None)
class ItemResponse(ItemBase):
    id: int
