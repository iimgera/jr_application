from typing import Dict, Any

from pydantic import BaseModel, Field

from src.apps.application.models import TemplateTypeEnum


class GeneratedDocumentResponse(BaseModel):
    uuid: str
    final_html: str

    class Config:
        model_config = {"from_attributes": True}


class GeneratedDocumentRequest(BaseModel):
    application_uuid: str
    template_type: TemplateTypeEnum
    data: Dict[str, Any] = Field(default_factory=dict, example={})

    class Config:
        json_schema_extra = {
            "example": {
                "application_uuid": "string",
                "template_type": "string",
                "data": {}
            }
        }


class CreateSignedDocumentSchema(BaseModel):
    uuid: str
    signed_data: Dict[str, Any] = Field(default_factory=dict, example={})

    class Config:
        json_schema_extra = {
            "example": {
                "uuid": "string",
                "data": {}
            }
        }
