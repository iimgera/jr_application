from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import Query
from sqlalchemy.exc import SQLAlchemyError
from math import ceil
from sqlalchemy import func
from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel


class PaginationService:
    """Handles paginated database queries with next/previous links"""

    def __init__(self, db: AsyncSession, query: Query, page: int = 1, limit: int = 20):
        self.db = db
        self.query = query
        self.page = max(page, 1)  # Ensure page is at least 1
        self.limit = max(limit, 1)  # Ensure limit is at least 1

    def _get_next_page(self, total_pages: int) -> int | None:
        """Return next page number if available"""
        return self.page + 1 if self.page < total_pages else None

    def _get_previous_page(self) -> int | None:
        """Return previous page number if available"""
        return self.page - 1 if self.page > 1 else None

    async def paginate(self):
        """Paginate a query and return structured data"""
        try:
            # Get total count of items
            total_count_query = await self.db.execute(
                select(func.count()).select_from(self.query.subquery())
            )
            total_count = total_count_query.scalar() or 0

            total_pages = ceil(total_count / self.limit) if total_count > 0 else 1
            offset = (self.page - 1) * self.limit

            # Fetch paginated data
            paginated_query = self.query.offset(offset).limit(self.limit)
            results = await self.db.execute(paginated_query)
            items = results.unique().scalars().all()

            # Build response similar to DRF paginator
            return {
                "count": total_count,
                "num_pages": total_pages,
                "page_size": self.limit,
                "current_page": self.page,
                "next": self._get_next_page(total_pages),
                "previous": self._get_previous_page(),
                "results": jsonable_encoder(items)
            }

        except SQLAlchemyError as e:
            print(f"Database error in pagination: {e}")
            return {
                "count": 0,
                "num_pages": 0,
                "page_size": self.limit,
                "current_page": self.page,
                "next": None,
                "previous": None,
                "results": []
            }


T = TypeVar("T")


class PageSchema(BaseModel, Generic[T]):
    count: int
    num_pages: int
    page_size: int
    current_page: int
    next: Optional[int]
    previous: Optional[int]
    results: List[T]
