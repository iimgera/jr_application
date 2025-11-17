from datetime import date
from pydantic import BaseModel


class ApplicationWorkActivityBase(BaseModel):
    organization_name: str
    position_id: int
    start_date: date
    end_date: date
    actual_work: bool

    class Config:
        from_attributes = True


class ApplicationWorkActivityResponse(ApplicationWorkActivityBase):
    uuid: str
    application_uuid: str


class ApplicationWorkActivityCreate(ApplicationWorkActivityBase):
    application_uuid: str


class ApplicationWorkActivityUpdate(ApplicationWorkActivityBase):
    pass
