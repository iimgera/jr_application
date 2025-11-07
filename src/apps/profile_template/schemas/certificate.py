from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class CertificateBase(BaseModel):
    topic: str
    issued_by: str
    start_date: date
    end_date: Optional[date] = None
    country_id: int
    city_id: int
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(CertificateBase):
    pass


class CertificateUpdate(CertificateBase):
    pass


class CertificateResponse(CertificateBase):
    uuid: str
    user_id: int

    model_config = {"from_attributes": True}
