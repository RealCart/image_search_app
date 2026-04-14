from datetime import datetime

from pydantic import BaseModel, Field


class ImageItem(BaseModel):
    id: str
    title: str
    image_url: str
    thumbnail_url: str
    source_page: str | None = None
    width: int | None = None
    height: int | None = None
    tags: list[str] = Field(default_factory=list)


class ImageSearchResponse(BaseModel):
    query: str
    provider: str
    total: int
    page: int
    per_page: int
    results: list[ImageItem]


class SearchHistoryItem(BaseModel):
    id: int
    query: str
    provider: str
    total_results: int
    top_preview_url: str | None
    created_at: datetime

    class Config:
        from_attributes = True
