from pydantic import BaseModel


class ApplicationCommentBaseSchema(BaseModel):
    text: str
    model_type: str
    object_id: int
    pin: str
    user_id: str
    parent_uuid: str

    class Config:
        from_attributes = True


class ApplicationCommentResponse(ApplicationCommentBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationCommentCreate(ApplicationCommentBaseSchema):
    application_uuid: str


class ApplicationCommentUpdate(ApplicationCommentBaseSchema):
    pass
