from typing import Any, Dict

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from fastapi import status

from src.apps.profile_template.endpoints.work_activity import _positions_to_map
from src.dependencies.database import get_db
from src.services.pagination import PageSchema, PaginationService
from src.services.base_service import BaseService
from src.apps.profile_template.models import Relative
from src.apps.profile_template.schemas.relative import (
    RelativeResponse,
    RelativeCreate,
    RelativeUpdate,
)
from src.services.reference import ReferenceService

router = APIRouter(tags=["Profile Relatives API"])


def _find_position_for_pid(pid: Any, positions: Any, positions_map: Dict[Any, Dict]) -> Dict | None:

    if pid in positions_map:
        return positions_map[pid]
    try:
        pid_str = str(pid)
    except Exception:
        pid_str = None
    if pid_str and pid_str in positions_map:
        return positions_map[pid_str]

    if not positions:
        return None

    pos_list = positions
    if isinstance(positions, dict):
        for key in ("results", "data", "items"):
            if key in positions and isinstance(positions[key], list):
                pos_list = positions[key]
                break
        else:
            pos_list = [positions]

    if not isinstance(pos_list, (list, tuple)):
        pos_list = [pos_list]

    for p in pos_list:
        if not isinstance(p, dict):
            if p == pid or (pid_str is not None and str(p) == pid_str):
                return {"id": p}
            continue

        for cand in ("id", "position_id", "uuid", "code", "value"):
            val = p.get(cand)
            if val is None:
                continue
            if val == pid or (pid_str is not None and str(val) == pid_str):
                return p
    return None


@router.get("/public/relatives", response_model=PageSchema[RelativeResponse])
async def list_relatives(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, Relative).get_all(search, page=page, limit=limit)
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "citizenship_id": ("citizenships", "citizenships"),
        "employment_type_id": ("employment_types", "employment_type"),
        "relationship_type_id": ("relationship_types", "relationship_type"),
    }

    import asyncio
    async def _fetch_ref(name: str):
        try:
            return await ReferenceService.get_reference_dict(name=name)
        except Exception:
            return None

    tasks = {field: asyncio.create_task(_fetch_ref(name)) for field, (name, _) in refs.items()}
    await asyncio.gather(*tasks.values())

    maps = {}
    for field, task in tasks.items():
        positions = task.result()
        maps[field] = _positions_to_map(positions) if positions else {}

    for item in paginated.get("results", []):
        for field, (_name, out_key) in refs.items():
            pid = item.get(field)
            pos = maps.get(field, {}).get(pid)
            if pos is None:
                raw = None
                try:
                    raw_task = tasks.get(field)
                    raw = raw_task.result() if raw_task else None
                except Exception:
                    raw = None
                if pos is None and raw:
                    pos = _find_position_for_pid(pid, raw, maps.get(field, {}))
            item[out_key] = pos

    return paginated


@router.get("/public/relatives/{relative_uuid}", response_model=RelativeResponse)
async def get_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, Relative).get_by_id(Relative, relative_uuid)


@router.post("/public/relatives")
async def create_relative(relative: RelativeCreate, db: AsyncSession = Depends(get_db)):
    if relative.citizenship_id:
        await ReferenceService.get_reference_item("citizenships", relative.citizenship_id)
    if relative.employment_type_id:
        await ReferenceService.get_reference_item("employment_types", relative.employment_type_id)
    if relative.relationship_type_id:
        await ReferenceService.get_reference_item("relationship_types", relative.relationship_type_id)
    await BaseService(db, Relative).create_item(relative)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Relative created"})


@router.patch("/public/relatives/{relative_uuid}")
async def update_relative(relative_uuid: str, relative: RelativeUpdate, db: AsyncSession = Depends(get_db)):
    update_data = relative.model_dump(exclude_unset=True)
    if update_data.get("citizenship_id"):
        await ReferenceService.get_reference_item("citizenships", update_data.get("citizenship_id"))
    if update_data.get("employment_type_id"):
        await ReferenceService.get_reference_item("employment_types", update_data.get("employment_type_id"))
    if update_data.get("relationship_type_id"):
        await ReferenceService.get_reference_item("relationship_types", update_data.get("relationship_type_id"))

    await BaseService(db, Relative).update_item(relative_uuid, relative)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Relative updated"})


@router.delete("/public/relatives/{relative_uuid}")
async def delete_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Relative).soft_delete(relative_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Relative deleted"})
