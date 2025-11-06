from pydantic import BaseModel


class ApplicationSpeakerBaseSchema(BaseModel):
    pin: str
    user_id: str
    order_number: int
    refusal_reason_id: int
    actual_speaker: bool

    class Config:
        from_attributes = True


class ApplicationSpeakerResponse(ApplicationSpeakerBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationSpeakerCreate(ApplicationSpeakerBaseSchema):
    application_uuid: str


class ApplicationSpeakerUpdate(ApplicationSpeakerBaseSchema):
    pass
