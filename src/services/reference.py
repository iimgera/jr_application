from typing import Dict, Any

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


def _reference_dict_to_map(reference_dict: Any) -> Dict[Any, Dict]:
    if not reference_dict:
        return {}

    if isinstance(reference_dict, dict):
        for key in ("results", "data", "items"):
            if key in reference_dict and isinstance(reference_dict[key], list):
                reference_dict = reference_dict[key]
                break
        else:
            if all(isinstance(v, dict) for v in reference_dict.values()):
                m: Dict[Any, Dict] = {}
                for k, v in reference_dict.items():
                    m[k] = v
                    try:
                        ik = int(k)
                    except Exception:
                        ik = None
                    if ik is not None:
                        m[ik] = v
                return m
            reference_dict = [reference_dict]

    if not isinstance(reference_dict, (list, tuple)) or isinstance(reference_dict, (str, bytes)):
        reference_dict = [reference_dict]
    m: Dict[Any, Dict] = {}
    for p in reference_dict:
        if isinstance(p, dict):
            key = p.get("id")
            if key is None:
                for cand in ("id",):
                    if cand in p:
                        key = p[cand]
                        break
            m[key] = p
        else:
            m[p] = {"id": p}
    return m