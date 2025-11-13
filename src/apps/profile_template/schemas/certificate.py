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


class CertificateBase(BaseModel):
    topic: str
    issued_by: str
    user_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: date
    end_date: Optional[date] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(CertificateBase):
    user_id: int
    country_id: int
    city_id: int

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if end is not None:
            if end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
            if end > today:
                raise ValueError("end_date cannot be later than today's date.")
        return self


class CertificateUpdate(CertificateBase):
    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if end is not None:
            if end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
            if end > today:
                raise ValueError("end_date cannot be later than today's date.")
        return self


class CertificateResponse(CertificateBase):
    uuid: str
    country_id: Optional[int] = Field(default=None, exclude=True)
    city_id: Optional[int] = Field(default=None, exclude=True)
    country: Optional[CountrySchema] = None
    city: Optional[CitySchema] = None

    model_config = {"from_attributes": True}