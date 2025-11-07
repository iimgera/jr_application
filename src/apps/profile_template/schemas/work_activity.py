from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class WorkActivityBase(BaseModel):
    organization_name: Optional[str] = None
    user_id: int
    position_id: int
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    actual_work: Optional[bool] = None


class WorkActivityCreate(WorkActivityBase):
    pass


class WorkActivityUpdate(WorkActivityBase):
    # all fields optional for update
    organization_name: Optional[str] = None
    user_id: Optional[int] = None
    position_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    actual_work: Optional[bool] = None


class WorkActivityResponse(WorkActivityBase):
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

