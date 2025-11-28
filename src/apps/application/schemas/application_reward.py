from datetime import datetime
from typing import Optional
from pydantic import BaseModel, model_validator


class ApplicationRewardBaseSchema(BaseModel):
    date: datetime
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationRewardResponse(ApplicationRewardBaseSchema):
    uuid: str
    incentive_type: Optional[dict] = None
    issued_by: Optional[str] = None
    country: Optional[dict] = None
    city: Optional[dict] = None


class ApplicationRewardCreate(ApplicationRewardBaseSchema):
    incentive_type: int
    issued_by: str
    date: datetime
    country_id: int
    city_id: int
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_date(self):
        reward_date = self.date
        today = datetime.now(reward_date.tzinfo) if reward_date.tzinfo else datetime.now()

        if reward_date > today:
            raise ValueError("date cannot be in the future")

        return self


class ApplicationRewardUpdate(ApplicationRewardBaseSchema):
    incentive_type: Optional[int] = None
    issued_by: Optional[str] = None
    date: Optional[datetime] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_date(self):
        reward_date = self.date
        if reward_date is not None:
            today = datetime.now(reward_date.tzinfo) if reward_date.tzinfo else datetime.now()
            if reward_date > today:
                raise ValueError("date cannot be in the future")

        return self
