from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional, Dict


class WorkActivityBase(BaseModel):
    organization_name: Optional[str] = None
    department_name: Optional[str] = None
    user_id: int
    position_id: int
    start_date: datetime
    end_date: Optional[datetime] = None
    actual_work: bool


class WorkActivityCreate(WorkActivityBase):
    @model_validator(mode='after')
    def check_end_date(self):
        if self.actual_work:
            if self.end_date is not None:
                raise ValueError("end_date must be empty when actual_work is True")
        else:
            if self.end_date is None:
                raise ValueError("end_date is required when actual_work is False")
        return self


class WorkActivityUpdate(WorkActivityBase):
    @model_validator(mode='after')
    def check_end_date(self):
        if self.actual_work:
            if self.end_date is not None:
                raise ValueError("end_date must be empty when actual_work is True")
        else:
            if self.end_date is None:
                raise ValueError("end_date is required when actual_work is False")
        return self


class WorkActivityResponse(WorkActivityBase):
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    position: Optional[Dict] = None

    class Config:
        from_attributes = True

