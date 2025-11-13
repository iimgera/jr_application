from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator, ConfigDict


class CountrySchema(BaseModel):
    model_config = ConfigDict(extra='ignore')

    id: int
    name_ky: str
    name_ru: str
    is_active: bool


class CitySchema(BaseModel):
    model_config = ConfigDict(extra='ignore')

    id: int
    name_ky: str
    name_ru: str
    is_active: bool


class RewardBase(BaseModel):
    user_id: Optional[int] = None
    incentive_type: str
    issued_by: str
    date: date
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class RewardCreate(RewardBase):
    user_id: int
    country_id: int
    city_id: int

    @model_validator(mode='after')
    def validate_date(self):
        today = date.today()
        if self.date > today:
            raise ValueError("Date cannot be in the future")
        return self


class RewardUpdate(RewardBase):
    @model_validator(mode='after')
    def validate_date(self):
        today = date.today()
        if self.date > today:
            raise ValueError("Date cannot be in the future")
        return self


class RewardResponse(RewardBase):
    uuid: str
    country_id: Optional[int] = Field(default=None, exclude=True)
    city_id: Optional[int] = Field(default=None, exclude=True)
    country: Optional[CountrySchema] = None
    city: Optional[CitySchema] = None

    model_config = {"from_attributes": True}
