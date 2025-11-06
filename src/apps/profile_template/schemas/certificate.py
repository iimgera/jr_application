from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CertificateBase(BaseModel):
    topic: Optional[str] = Field(default=None, max_length=255)
    issued_by: Optional[str] = Field(default=None, max_length=255)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    country_id: Optional[int] = None
    city_id: Optional[int] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class CertificateCreate(CertificateBase):
    user_id: int


class CertificateUpdate(CertificateBase):
    pass


class CertificateResponse(CertificateBase):
    uuid: str
    user_id: int

    model_config = {"from_attributes": True}
