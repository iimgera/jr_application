from datetime import date
from typing import Optional
from pydantic import BaseModel, model_validator


class ApplicationWorkActivityBase(BaseModel):
    start_date: date
    end_date: date
    actual_work: bool = False

    class Config:
        from_attributes = True


class ApplicationWorkActivityResponse(ApplicationWorkActivityBase):
    uuid: str
    organization_name: Optional[str] = None
    position: Optional[dict] = None


class ApplicationWorkActivityCreate(ApplicationWorkActivityBase):
    organization_name: str
    position_id: int
    start_date: date
    end_date: date
    actual_work: bool = False

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start > today:
            raise ValueError("start_date cannot be in the future")

        if self.actual_work is False and end > today:
            raise ValueError("end_date cannot be in the future for non-actual work")

        if end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self


class ApplicationWorkActivityUpdate(ApplicationWorkActivityBase):
    organization_name: Optional[str] = None
    position_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    actual_work: Optional[bool] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start is not None and start > today:
            raise ValueError("start_date cannot be in the future")

        if self.actual_work is False and end is not None and end > today:
            raise ValueError("end_date cannot be in the future for non-actual work")

        if start is not None and end is not None and end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self
