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


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    github_stars: Optional[int] = 0
    tech_stack: Optional[List[str]] = None
    cover_image: Optional[str] = None
    detailed_intro: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    github_stars: Optional[int] = None
    tech_stack: Optional[List[str]] = None
    cover_image: Optional[str] = None
    detailed_intro: Optional[str] = None
    is_published: Optional[bool] = None


class ProjectOut(ProjectBase):
    id: int
    view_count: int
    github_stars: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectListOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    github_url: Optional[str]
    live_url: Optional[str]
    github_stars: int
    tech_stack: Optional[List[str]]
    cover_image: Optional[str]
    view_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class AdminLogin(BaseModel):
    username: str
    password: str
