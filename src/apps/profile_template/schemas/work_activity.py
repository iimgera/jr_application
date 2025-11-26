from pydantic import BaseModel, model_validator
from datetime import date, datetime
from typing import Optional, Dict


class WorkActivityCreate(BaseModel):
    organization_name: str
    department_name: str
    position_id: int
    start_date: date
    end_date: Optional[date] = None
    actual_work: bool

    @model_validator(mode='after')
    def validate_work_activity(self):
        today = date.today()

        if self.start_date > today:
            raise ValueError("start_date cannot be in the future")

        if self.actual_work:
            if self.end_date is not None:
                raise ValueError("end_date must be empty when actual_work is True")
        else:
            if self.end_date is None:
                raise ValueError("end_date is required when actual_work is False")
            if self.end_date > today:
                raise ValueError("end_date cannot be in the future")
            if self.end_date < self.start_date:
                raise ValueError("end_date cannot be earlier than start_date")

        return self


class WorkActivityUpdate(BaseModel):
    organization_name: Optional[str] = None
    department_name: Optional[str] = None
    position_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    actual_work: Optional[bool] = None

    @model_validator(mode='after')
    def validate_work_activity(self):
        today = date.today()

        if self.start_date is not None and self.start_date > today:
            raise ValueError("start_date cannot be in the future")

        if self.end_date is not None and self.end_date > today:
            raise ValueError("end_date cannot be in the future")

        if self.start_date is not None and self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("end_date cannot be earlier than start_date")

        if self.actual_work is not None:
            if self.actual_work and self.end_date is not None:
                raise ValueError("end_date must be empty when actual_work is True")
            elif not self.actual_work and self.end_date is None:
                pass

        return self


class WorkActivityResponse(BaseModel):
    uuid: str
    organization_name: str
    department_name: str
    start_date: date
    end_date: Optional[date] = None
    actual_work: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    position: Optional[Dict] = None

    class Config:
        from_attributes = True

