from pathlib import Path
from jinja2 import Environment, select_autoescape, FileSystemLoader
from src.apps.application.models import TemplateTypeEnum

TEMPLATE_MAP = {
    TemplateTypeEnum.application_template: "application_template.html"
}

TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates"

env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html", "xml"])
)
