import httpx
from src.core.config import settings


class ReferenceService:
    @staticmethod
    async def get_statuses(slug: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.REFERENCE_API_BASE}/statuses_dict?slug={slug}")
            response.raise_for_status()
            return response.json()

    @staticmethod
    async def get_status(status_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.REFERENCE_API_BASE}/statuses/{status_id}")
            response.raise_for_status()
            return response.json()
