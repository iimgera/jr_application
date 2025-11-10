from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class RewardBase(BaseModel):
    topic: str
    incentive_type: str
    issued_by: str
    date: date
    country_id: int
    city_id: int
    additional_info: Optional[str] = Field(default=None, max_length=255)


class RewardCreate(RewardBase):
    pass


class RewardUpdate(RewardBase):
    pass


class RewardResponse(RewardBase):
    uuid: str
    user_id: int

    model_config = {"from_attributes": True}
