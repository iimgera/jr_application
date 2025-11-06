from pydantic import BaseModel
from datetime import date

class ApplicationRewardBaseSchema(BaseModel):
    incentive_type: int
    issued_by: str
    date: date
    country_id: int
    city_id: int
    additional_info: str


class ApplicationRewardResponse(ApplicationRewardBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationRewardCreate(ApplicationRewardBaseSchema):
    application_uuid: str


class ApplicationRewardUpdate(ApplicationRewardBaseSchema):
    pass
