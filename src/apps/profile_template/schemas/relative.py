from pydantic import BaseModel
from typing import Optional


class RelativeBase(BaseModel):
    user_id: int
    pin: Optional[str] = None
    citizenship_id: Optional[int] = None
    first_name: Optional[str] = None
    second_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    gender_id: Optional[int] = None
    employment_type_id: Optional[int] = None
    relationship_type_id: Optional[int] = None
    additional_info: Optional[str] = None

    class Config:
        from_attributes = True


class RelativeResponse(RelativeBase):
    uuid: str
    citizenships: Optional[dict] = None
    employment_type: Optional[dict] = None
    relationship_type: Optional[dict] = None


class RelativeCreate(RelativeBase):
    user_id: int
    pin: str
    citizenship_id: int
    first_name: str
    second_name: str
    last_name: str
    full_name: str
    gender_id: int
    employment_type_id: int
    relationship_type_id: int
    additional_info: Optional[str] = None


class RelativeUpdate(RelativeBase):
    pass

