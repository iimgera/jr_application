from datetime import date
from typing import Optional

from pydantic import BaseModel


class EducationBaseSchema(BaseModel):
    university_id: Optional[int] = None
    specialization_id: Optional[int] = None
    study_form_id: Optional[int] = None
    degree_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: date
    end_date: date
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class EducationResponse(EducationBaseSchema):
    uuid: str
    university: Optional[dict] = None
    specialization: Optional[dict] = None
    study_form: Optional[dict] = None
    degree: Optional[dict] = None
    country: Optional[dict] = None
    city: Optional[dict] = None


class EducationCreate(EducationBaseSchema):
    university_id: int
    specialization_id: int
    study_form_id: int
    degree_id: int
    country_id: int
    city_id: int
    start_date: date
    end_date: date
    additional_info: Optional[str] = None


class EducationUpdate(EducationBaseSchema):
    university_id: Optional[int] = None
    specialization_id: Optional[int] = None
    study_form_id: Optional[int] = None
    degree_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    additional_info: Optional[str] = None
