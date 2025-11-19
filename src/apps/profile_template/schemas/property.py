from typing import Optional

from pydantic import BaseModel, Field


class PropertyBase(BaseModel):
    user_id: int
    pin: Optional[str] = None
    property_type_id: int
    description: Optional[str] = None
    additional_info: Optional[str] = Field(default=None, max_length=255)


class PropertyCreate(PropertyBase):
    user_id: int


class PropertyUpdate(PropertyBase):
    user_id: int


class PropertyResponse(PropertyBase):
    uuid: str
    user_id: int

