from pydantic import BaseModel


class ApplicationAttachmentBaseSchema(BaseModel):
    name_ru: str
    name_ky: str
    attachment_type_id: str
    model_type: str
    object_id: str
    file_url: str


class ApplicationAttachmentResponse(ApplicationAttachmentBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationAttachmentCreate(ApplicationAttachmentBaseSchema):
    application_uuid: str


class ApplicationAttachmentUpdate(ApplicationAttachmentBaseSchema):
    application_uuid: str
