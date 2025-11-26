from pydantic import BaseModel
from typing import Optional


class RelativeBase(BaseModel):
    pin: str
    first_name: str
    second_name: str
    last_name: str
    full_name: str
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class RelativeResponse(RelativeBase):
    uuid: str
    # gender: Optional[dict] = None
    citizenship: Optional[dict] = None
    employment_type: Optional[dict] = None
    relationship_type: Optional[dict] = None


class RelativeCreate(RelativeBase):
    citizenship_id: int
    # gender_id: int
    employment_type_id: int
    relationship_type_id: int
    pin: str
    first_name: str
    second_name: str
    last_name: str
    full_name: str
    additional_info: Optional[str] = None


class RelativeUpdate(RelativeBase):
    citizenship_id: Optional[int] = None
    # gender_id: Optional[int] = None
    employment_type_id: Optional[int] = None
    relationship_type_id: Optional[int] = None
    pin: Optional[str] = None
    first_name: Optional[str] = None
    second_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    additional_info: Optional[str] = None
