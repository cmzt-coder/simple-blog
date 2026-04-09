from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class ArticleBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    category: str
    tags: Optional[List[str]] = None
    cover_image: Optional[str] = None


class ArticleCreate(ArticleBase):
    pass


class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    cover_image: Optional[str] = None
    is_published: Optional[bool] = None


class ArticleOut(ArticleBase):
    id: int
    view_count: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ArticleListOut(BaseModel):
    id: int
    title: str
    summary: Optional[str]
    category: str
    tags: Optional[List[str]]
    cover_image: Optional[str]
    view_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class AdminLogin(BaseModel):
    username: str
    password: str
