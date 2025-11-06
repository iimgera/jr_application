from pydantic import BaseModel
from datetime import date


class ApplicationApplicantBaseSchema(BaseModel):
    pin: str
    citizenship_id: int
    first_name: str
    second_name: str
    last_name: str
    full_name: str
    birth_date: date
    email: str
    gender_id: int
    phone: str
    registered_address: str
    actual_address: str
    additional_info: str
    additional_email: str
    additional_phone: str

    class Config:
        from_attributes = True


class ApplicationApplicantResponse(ApplicationApplicantBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationApplicantCreate(ApplicationApplicantBaseSchema):
    application_uuid: str


class ApplicationApplicantUpdate(ApplicationApplicantBaseSchema):
    pass
