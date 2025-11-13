import httpx
from src.core.config import settings
from fastapi import HTTPException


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

    @staticmethod
    async def get_reference_dict(name: str) -> list:
        url = f"{settings.REFERENCE_API_BASE}/{name}_dict"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=502, detail=f"Reference service error: {e}")
            except Exception as e:
                raise HTTPException(status_code=502, detail=f"Reference service unreachable: {e}")

    @staticmethod
    async def get_reference_item(name: str, item_id: int) -> dict:
        url = f"{settings.REFERENCE_API_BASE}/{name}/{item_id}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url)
                if resp.status_code == 404:
                    raise HTTPException(status_code=400, detail=f"Reference item {name} with id={item_id} not found")
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=502, detail=f"Reference service error: {e}")
            except Exception as e:
                raise HTTPException(status_code=502, detail=f"Reference service unreachable: {e}")

    @staticmethod
    async def get_country(country_id: int) -> dict:
        url = f"{settings.REFERENCE_API_BASE}/countries/{country_id}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url)
                if resp.status_code == 404:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Country with id={country_id} not found in reference service"
                    )
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(
                    status_code=502,
                    detail=f"Reference service error: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=502,
                    detail=f"Reference service unreachable: {e}"
                )

    @staticmethod
    async def get_city(city_id: int) -> dict:
        url = f"{settings.REFERENCE_API_BASE}/cities/{city_id}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url)
                if resp.status_code == 404:
                    raise HTTPException(
                        status_code=400,
                        detail=f"City with id={city_id} not found in reference service"
                    )
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(
                    status_code=502,
                    detail=f"Reference service error: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=502,
                    detail=f"Reference service unreachable: {e}"
                )
