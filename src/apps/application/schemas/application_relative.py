from pydantic import BaseModel


class ApplicationRelativeBaseSchema(BaseModel):
    pin: str
    citizenship_id: int
    first_name: str
    second_name: str
    last_name: str
    full_name: str
    gender_id: int
    employment_type_id: int
    relationship_type_id: int
    additional_info: str

    class Config:
        from_attributes = True


class ApplicationRelativeResponse(ApplicationRelativeBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationRelativeCreate(ApplicationRelativeBaseSchema):
    application_uuid: str


class ApplicationRelativeUpdate(ApplicationRelativeBaseSchema):
    pass
