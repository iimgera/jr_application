from datetime import date
from typing import Optional
from pydantic import BaseModel, model_validator


class ApplicationCertificateBaseSchema(BaseModel):
    start_date: date
    end_date: date
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationCertificateResponse(ApplicationCertificateBaseSchema):
    uuid: str
    topic: Optional[str] = None
    issued_by: Optional[str] = None
    country: Optional[dict] = None
    city: Optional[dict] = None


class ApplicationCertificateCreate(ApplicationCertificateBaseSchema):
    topic: str
    issued_by: str
    country_id: int
    city_id: int
    start_date: date
    end_date: date
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start > today:
            raise ValueError("start_date cannot be in the future")

        if end > today:
            raise ValueError("end_date cannot be in the future")

        if end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self


class ApplicationCertificateUpdate(ApplicationCertificateBaseSchema):
    topic: Optional[str] = None
    issued_by: Optional[str] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    additional_info: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        start = self.start_date
        end = self.end_date
        today = date.today()

        if start is not None and start > today:
            raise ValueError("start_date cannot be in the future")

        if end is not None and end > today:
            raise ValueError("end_date cannot be in the future")

        if start is not None and end is not None and end < start:
            raise ValueError("end_date cannot be earlier than start_date")

        return self
