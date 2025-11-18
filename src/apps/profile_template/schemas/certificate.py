from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class CertificateBase(BaseModel):
    topic: str
    issued_by: str
    user_id: Optional[int] = None
    country_id: int
    city_id: int
    start_date: date
    end_date: Optional[date] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(BaseModel):
    topic: str
    issued_by: str
    country_id: int
    city_id: int
    start_date: date
    end_date: Optional[date] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start > today:
            raise ValueError("start_date cannot be in the future")

        if end is not None:
            if end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
            if end > today:
                raise ValueError("end_date cannot be later than today's date.")
        return self


class CertificateUpdate(BaseModel):
    topic: Optional[str] = None
    issued_by: Optional[str] = None
    user_id: Optional[int] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start is not None and start > today:
            raise ValueError("start_date cannot be in the future")

        if end is not None:
            if end > today:
                raise ValueError("end_date cannot be later than today's date.")
            if start is not None and end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
        return self


class CertificateResponse(CertificateBase):
    uuid: str
    user_id: int
