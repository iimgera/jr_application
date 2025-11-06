from pydantic import BaseModel


class ApplicationPropertyBaseSchema(BaseModel):
    pin: str
    property_type_id: int
    description: str
    additional_info: str

    class Config:
        from_attributes = True


class ApplicationPropertyResponse(ApplicationPropertyBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationPropertyCreate(ApplicationPropertyBaseSchema):
    application_uuid: str


class ApplicationPropertyUpdate(ApplicationPropertyBaseSchema):
    pass
