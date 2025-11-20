from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class ApplicationEducationBaseSchema(BaseModel):
    university_id: Optional[int] = None
    specialization_id: Optional[int] = None
    study_form_id: Optional[int] = None
    degree_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: datetime
    end_date: datetime
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationEducationResponse(ApplicationEducationBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationEducationCreate(ApplicationEducationBaseSchema):
    university_id: int
    specialization_id: int
    study_form_id: int
    degree_id: int
    country_id: int
    city_id: int
    start_date: datetime
    end_date: datetime
    additional_info: Optional[str] = None


class ApplicationEducationUpdate(ApplicationEducationBaseSchema):
    university_id: Optional[int] = None
    specialization_id: Optional[int] = None
    study_form_id: Optional[int] = None
    degree_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    additional_info: Optional[str] = None
