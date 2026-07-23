# core/pagination.py
from math import ceil
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select


async def paginate(
    db: AsyncSession,
    query: Select,
    page: int = 1,
    limit: int = 20,
    max_limit: int = 100,
) -> dict[str, Any]:
    page = max(1, page)
    limit = max(1, min(limit, max_limit))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    paged_query = query.offset((page - 1) * limit).limit(limit)

    result = await db.execute(paged_query)
    items = result.scalars().all()

    pages = ceil(total / limit) if total > 0 else 0

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages,
    }
