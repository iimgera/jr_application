from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CertificateBase(BaseModel):
    person_id: Optional[int] = None
    topic: Optional[str] = Field(default=None, max_length=255)
    issued_by: Optional[str] = Field(default=None, max_length=255)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(CertificateBase):
    pass


class CertificateUpdate(CertificateBase):
    pass


class CertificateResponse(CertificateBase):
    uuid: str

    model_config = {"from_attributes": True}
