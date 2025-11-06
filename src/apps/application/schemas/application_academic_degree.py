from pydantic import BaseModel
from datetime import date


class ApplicationAcademicDegreeBaseSchema(BaseModel):
    qualification_degree_id: int
    topic: str
    issued_by: str
    date: date
    country_id: int
    city_id: int
    additional_info: str

    class Config:
        from_attributes = True


class ApplicationAcademicDegreeResponse(ApplicationAcademicDegreeBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationAcademicDegreeCreate(ApplicationAcademicDegreeBaseSchema):
    application_uuid: str


class ApplicationAcademicDegreeUpdate(ApplicationAcademicDegreeBaseSchema):
    pass
