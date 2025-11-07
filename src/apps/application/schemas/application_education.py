from datetime import date

from pydantic import BaseModel


class ApplicationEducationBaseSchema(BaseModel):
    university_id: int
    specialization_id: int
    study_form_id: int
    degree_id: int
    country_id: int
    city_id: int
    start_date: date
    end_date: date
    additional_info: str

    class Config:
        from_attributes = True


class ApplicationEducationResponse(ApplicationEducationBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationEducationCreate(ApplicationEducationBaseSchema):
    application_uuid: str


class ApplicationEducationUpdate(ApplicationEducationBaseSchema):
    pass
