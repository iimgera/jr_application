from typing import Optional

from pydantic import BaseModel, Field


class PropertyBase(BaseModel):
    pin: Optional[str] = None
    description: Optional[str] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)

    class Config:
        from_attributes = True


class PropertyCreate(PropertyBase):
    pin: str
    property_type_id: int
    description: Optional[str] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class PropertyUpdate(PropertyBase):
    property_type_id: Optional[int] = None


class PropertyResponse(PropertyBase):
    uuid: str
    property_type: Optional[dict] = None

