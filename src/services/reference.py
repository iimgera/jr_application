from typing import Dict, Any, List, Optional, Tuple
import asyncio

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
    async def validate_reference_ids(references: Dict[str, Optional[int]]) -> None:
        """
        Validate multiple reference IDs in parallel.

        Args:
            references: Dict with reference name as key and ID as value
                       Example: {"countries": 1, "cities": 2}

        Raises:
            HTTPException: If any reference ID is invalid
        """
        async def _validate(name: str, ref_id: Optional[int]):
            if ref_id is None:
                return
            await ReferenceService.get_reference_item(name, ref_id)

        tasks = [_validate(name, ref_id) for name, ref_id in references.items()]
        await asyncio.gather(*tasks)

    @staticmethod
    async def enrich_with_references(
        items: List[Dict[str, Any]],
        refs: Dict[str, Tuple[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Enrich list of items with reference data in parallel.

        Args:
            items: List of dictionaries to enrich
            refs: Mapping of field_id -> (reference_name, output_key)
                  Example: {"country_id": ("countries", "country")}

        Returns:
            Enriched list of items
        """
        if not items:
            return items

        async def _fetch_ref(name: str):
            try:
                return await ReferenceService.get_reference_dict(name=name)
            except Exception:
                return None

        tasks = {field: asyncio.create_task(_fetch_ref(name)) for field, (name, _) in refs.items()}
        await asyncio.gather(*tasks.values())

        maps = {
            field: _reference_dict_to_map(task.result()) if task.result() else {}
            for field, task in tasks.items()
        }

        for item in items:
            for field, (_, out_key) in refs.items():
                ref_id = item.get(field)
                if ref_id:
                    ref_map = maps.get(field, {})
                    item[out_key] = ref_map.get(ref_id) or ref_map.get(str(ref_id))
                else:
                    item[out_key] = None

        return items

    @staticmethod
    async def enrich_item_with_references(
        item: Dict[str, Any],
        refs: Dict[str, Tuple[str, str]]
    ) -> Dict[str, Any]:
        """
        Enrich a single item with reference data in parallel.

        Args:
            item: Dictionary to enrich
            refs: Mapping of field_id -> (reference_name, output_key)
                  Example: {"country_id": ("countries", "country")}

        Returns:
            Enriched item
        """
        async def _fetch_ref_item(name: str, ref_id: Optional[int]):
            if ref_id is None:
                return None
            try:
                return await ReferenceService.get_reference_item(name, ref_id)
            except Exception:
                return None

        tasks = {
            field: asyncio.create_task(_fetch_ref_item(name, item.get(field)))
            for field, (name, _) in refs.items()
        }
        await asyncio.gather(*tasks.values())

        for field, task in tasks.items():
            _, out_key = refs[field]
            item[out_key] = task.result()

        return item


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