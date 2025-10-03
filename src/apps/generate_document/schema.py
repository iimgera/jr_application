from pydantic import BaseModel

from src.apps.application.models import TemplateTypeEnum


class GenerateDocumentResponse(BaseModel):
    uuid: str
    final_html: str

    class Config:
        model_config = {"from_attributes": True}


class GenerateDocumentRequest(BaseModel):
    template_type: TemplateTypeEnum
    data: dict