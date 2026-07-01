from datetime import datetime

from pydantic import BaseModel,Field
from app.schemas.tag import TagResponse
from app.schemas.category import CategoryResponse

class BookmarkCreate(BaseModel):
    url:str = Field(...,max_length=500, description="网页地址")
    category_id:int | None = None
    is_private:bool = False

class BookmarkUpdate(BaseModel):
    url: str | None = Field(None, max_length=500)
    title: str | None = Field(None, max_length=200)
    description: str | None = None
    category_id: int | None = None
    is_private: bool | None = None

class BookmarkAddTags(BaseModel):
    tag_ids:list[int]

class BookmarkAsyncData(BaseModel):
    bookmark_id:int

class BookmarkResponse(BaseModel):
    id: int
    url: str
    title: str
    description: str | None = None
    favicon: str | None = None
    is_private: bool
    category_id: int | None = None
    category: CategoryResponse | None = None
    tags: list[TagResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}