from datetime import datetime
from pydantic import BaseModel


class ApplicationBaseSchema(BaseModel):
    submission_datetime: datetime
    language: str
    competition_id: int
    status: str

    class Config:
        from_attributes = True


class ApplicationResponse(ApplicationBaseSchema):
    uuid: str


class ApplicationCreate(ApplicationBaseSchema):
    pass


class ApplicationUpdate(ApplicationBaseSchema):
    pass
