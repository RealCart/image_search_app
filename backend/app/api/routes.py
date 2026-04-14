from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.search import SearchQuery
from app.schemas.search import ImageSearchResponse, SearchHistoryItem
from app.services.providers import ImageProviderError, get_provider

router = APIRouter()


@router.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/search", response_model=ImageSearchResponse)
async def search_images(
    q: str = Query(..., min_length=1, max_length=120, description="Search query"),
    page: int = Query(1, ge=1),
    per_page: int = Query(12, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> ImageSearchResponse:
    provider = get_provider()
    try:
        result = await provider.search(q, page=page, per_page=per_page)
    except ImageProviderError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=502, detail="Image provider request failed") from exc

    history = SearchQuery(
        query=q,
        provider=result.provider,
        total_results=result.total,
        top_preview_url=result.results[0].thumbnail_url if result.results else None,
    )
    db.add(history)
    await db.commit()

    return result


@router.get("/history", response_model=list[SearchHistoryItem])
async def get_history(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[SearchHistoryItem]:
    statement = select(SearchQuery).order_by(desc(SearchQuery.created_at)).limit(limit)
    result = await db.execute(statement)
    return list(result.scalars().all())
