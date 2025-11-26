from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator


class AcademicDegreeBase(BaseModel):
    topic: str
    issued_by: str
    date: date
    additional_info: Optional[str] = Field(default=None, max_length=255)

    class Config:
        from_attributes = True


class AcademicDegreeCreate(BaseModel):
    qualification_degree_id: int
    topic: str
    issued_by: str
    date: date
    country_id: int
    city_id: int
    additional_info: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode='after')
    def validate_date(self):
        today = date.today()
        if self.date > today:
            raise ValueError("Date cannot be in the future")
        return self


class AcademicDegreeUpdate(BaseModel):
    qualification_degree_id: Optional[int] = None
    topic: Optional[str] = None
    issued_by: Optional[str] = None
    date: Optional[date] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode='after')
    def validate_date(self):
        if self.date is not None:
            today = date.today()
            if self.date > today:
                raise ValueError("Date cannot be in the future")
        return self


class AcademicDegreeResponse(AcademicDegreeBase):
    uuid: str
    qualification_degree: Optional[dict] = None
    country: Optional[dict] = None
    city: Optional[dict] = None
