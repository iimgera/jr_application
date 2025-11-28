from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, model_validator


class ApplicationEducationBaseSchema(BaseModel):
    start_date: date
    end_date: date
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationEducationResponse(ApplicationEducationBaseSchema):
    uuid: str
    university: Optional[dict] = None
    specialization: Optional[dict] = None
    study_form: Optional[dict] = None
    degree: Optional[dict] = None
    country: Optional[dict] = None
    city: Optional[dict] = None


class ApplicationEducationCreate(ApplicationEducationBaseSchema):
    university_id: int
    specialization_id: int
    study_form_id: int
    degree_id: int
    country_id: int
    city_id: int
    start_date: date
    end_date: date
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start > today:
            raise ValueError("start_date cannot be in the future")

        if end > today:
            raise ValueError("end_date cannot be in the future")

        if end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self


class ApplicationEducationUpdate(ApplicationEducationBaseSchema):
    university_id: Optional[int] = None
    specialization_id: Optional[int] = None
    study_form_id: Optional[int] = None
    degree_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start is not None and start > today:
            raise ValueError("start_date cannot be in the future")

        if end is not None and end > today:
            raise ValueError("end_date cannot be in the future")

        if start is not None and end is not None and end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self

