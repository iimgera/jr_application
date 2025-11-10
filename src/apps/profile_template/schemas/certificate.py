from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class CertificateBase(BaseModel):
    topic: str
    issued_by: str
    start_date: date
    end_date: Optional[date] = None
    country_id: int
    city_id: int
    additional_info: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_dates(self, values):
        start = values.start_date
        end = values.end_date
        today = date.today()

        if end is not None:
            if end < start:
                raise ValueError("end_date cannot be earlier than the start date.")
            if end > today:
                raise ValueError("end_date cannot be later than today's date.")
        return values


class CertificateCreate(CertificateBase):
    pass


class CertificateUpdate(CertificateBase):
    pass


class CertificateResponse(CertificateBase):
    uuid: str
    user_id: int

    model_config = {"from_attributes": True}
