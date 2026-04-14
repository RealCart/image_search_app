from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.schemas.search import ImageItem, ImageSearchResponse


DEMO_RESULTS = [
    {
        "id": "demo-1",
        "title": "Mountain sunrise",
        "image_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee",
        "thumbnail_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=400",
        "source_page": "https://unsplash.com/photos/6dW3xyQvcYE",
        "width": 1920,
        "height": 1280,
        "tags": ["mountain", "sunrise", "nature"],
    },
    {
        "id": "demo-2",
        "title": "City night lights",
        "image_url": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df",
        "thumbnail_url": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=400",
        "source_page": "https://unsplash.com/photos/_RBcxo9AU-U",
        "width": 1920,
        "height": 1281,
        "tags": ["city", "night", "lights"],
    },
    {
        "id": "demo-3",
        "title": "Forest path",
        "image_url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",
        "thumbnail_url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=400",
        "source_page": "https://unsplash.com/photos/01_igFr7hd4",
        "width": 1920,
        "height": 1278,
        "tags": ["forest", "path", "green"],
    },
]


class ImageProviderError(Exception):
    pass


class BaseImageProvider:
    name = "base"

    async def search(self, query: str, page: int = 1, per_page: int = 12) -> ImageSearchResponse:
        raise NotImplementedError


class DemoImageProvider(BaseImageProvider):
    name = "demo"

    async def search(self, query: str, page: int = 1, per_page: int = 12) -> ImageSearchResponse:
        filtered = [
            item for item in DEMO_RESULTS if query.lower() in item["title"].lower() or query.lower() in " ".join(item["tags"])
        ]
        if not filtered:
            filtered = DEMO_RESULTS
        results = [ImageItem(**item) for item in filtered[:per_page]]
        return ImageSearchResponse(
            query=query,
            provider=self.name,
            total=len(filtered),
            page=page,
            per_page=per_page,
            results=results,
        )


class PixabayProvider(BaseImageProvider):
    name = "pixabay"

    async def search(self, query: str, page: int = 1, per_page: int = 12) -> ImageSearchResponse:
        if not settings.pixabay_api_key:
            raise ImageProviderError("PIXABAY_API_KEY is not configured")

        params: dict[str, Any] = {
            "key": settings.pixabay_api_key,
            "q": query,
            "page": page,
            "per_page": min(per_page, 200),
            "image_type": "photo",
            "safesearch": "true",
        }

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(settings.pixabay_base_url, params=params)
            response.raise_for_status()
            data = response.json()

        hits = data.get("hits", [])
        results = [
            ImageItem(
                id=str(hit["id"]),
                title=hit.get("tags", "Pixabay image"),
                image_url=hit.get("largeImageURL") or hit.get("webformatURL"),
                thumbnail_url=hit.get("previewURL") or hit.get("webformatURL"),
                source_page=hit.get("pageURL"),
                width=hit.get("imageWidth"),
                height=hit.get("imageHeight"),
                tags=[tag.strip() for tag in hit.get("tags", "").split(",") if tag.strip()],
            )
            for hit in hits
        ]

        return ImageSearchResponse(
            query=query,
            provider=self.name,
            total=data.get("totalHits", len(results)),
            page=page,
            per_page=per_page,
            results=results,
        )


PROVIDERS = {
    "demo": DemoImageProvider(),
    "pixabay": PixabayProvider(),
}


def get_provider() -> BaseImageProvider:
    return PROVIDERS.get(settings.image_provider, DemoImageProvider())
