from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class CertificateBase(BaseModel):
    topic: Optional[str] = None
    issued_by: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)

    class Config:
        from_attributes = True


class CertificateCreate(CertificateBase):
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
        return self


class CertificateUpdate(CertificateBase):
    country_id: Optional[int] = None
    city_id: Optional[int] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start is not None and start > today:
            raise ValueError("start_date cannot be in the future")

        if end is not None and start is not None:
            if end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
        return self


class CertificateResponse(CertificateBase):
    uuid: str
    country: Optional[dict] = None
    city: Optional[dict] = None
