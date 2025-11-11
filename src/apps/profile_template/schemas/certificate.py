from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class CountrySchema(BaseModel):
    id: int
    name: str


class CitySchema(BaseModel):
    id: int
    name: str


class CertificateBase(BaseModel):
    topic: str
    issued_by: str
    start_date: date
    end_date: Optional[date] = None
    country_id: Optional[CountrySchema] = None
    city_id: Optional[CitySchema] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(CertificateBase):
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
    user_id: int
    country: Optional[CountrySchema] = None
    city: Optional[CitySchema] = None

    model_config = {"from_attributes": True}
