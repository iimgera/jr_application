from typing import Optional

from pydantic import BaseModel, Field


class PropertyBase(BaseModel):
    pin: Optional[str] = None
    property_type_id: int
    description: Optional[str] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(PropertyBase):
    pass


class PropertyResponse(PropertyBase):
    uuid: str

