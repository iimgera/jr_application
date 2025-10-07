from typing import Dict, Any

from pydantic import BaseModel, Field

from src.apps.application.models import TemplateTypeEnum


class GenerateDocumentResponse(BaseModel):
    uuid: str
    final_html: str

    class Config:
        model_config = {"from_attributes": True}


class GenerateDocumentRequest(BaseModel):
    template_type: TemplateTypeEnum
    data: Dict[str, Any] = Field(default_factory=dict, example={})

    class Config:
        json_schema_extra = {
            "example": {
                "template_type": "application_template",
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
