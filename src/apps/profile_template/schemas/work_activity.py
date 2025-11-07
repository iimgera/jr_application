from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class WorkActivityBase(BaseModel):
    organization_name: str
    department_name: str
    user_id: int
    position_id: int
    start_date: datetime
    end_date: Optional[datetime] = None
    actual_work: bool


class WorkActivityCreate(WorkActivityBase):
    pass


class WorkActivityUpdate(WorkActivityBase):
    pass


class WorkActivityResponse(WorkActivityBase):
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

