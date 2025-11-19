from fastapi import FastAPI
from src.apps.application.endpoints.application import router as application_router
from src.apps.application.endpoints.application_rule import router as application_rule_router
from src.apps.application.endpoints.application_paper import router as application_paper_router
from src.apps.application.endpoints.application_applicant import router as application_applicant_router
from src.apps.application.endpoints.application_education import router as application_education_router
from src.apps.application.endpoints.application_work_activity import router as application_work_activity_router
from src.apps.application.endpoints.application_certificate import router as application_certificate_router
from src.apps.application.endpoints.application_reward import router as application_reward_router
from src.apps.application.endpoints.application_academic_degree import router as application_academic_degree_router
from src.apps.application.endpoints.application_relative import router as application_relative_router
from src.apps.application.endpoints.application_property import router as application_property_router
from src.apps.application.endpoints.application_question import router as application_question_router
from src.apps.application.endpoints.application_answer import router as application_answer_router
from src.apps.application.endpoints.application_attachment import router as application_attachment_router
from src.apps.application.endpoints.application_comment import router as application_comment_router
from src.apps.application.endpoints.application_speaker import router as application_speaker_router
from src.apps.profile_template.endpoints.education import router as education_router
from src.apps.profile_template.endpoints.work_activity import router as work_activity_router
from src.apps.profile_template.endpoints.certificate import router as certificate_router
from src.apps.profile_template.endpoints.reward import router as reward_router
from src.apps.profile_template.endpoints.academic_degree import router as academic_degree_router
from src.apps.profile_template.endpoints.relative import router as relative_router
from src.apps.profile_template.endpoints.property import router as property_router
from src.apps.generate_document.endpoints import generate_doc_router
from src.apps.attachment.endpoints import router as attachment_router
from fastapi.middleware.cors import CORSMiddleware
from src.core.config import settings


if settings.IS_PRODUCTION:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
else:
    app = FastAPI(
        title="Application Service API",
        version="1.0",
        description="Backend API for Application Service",
    )

# Application Routers
app.include_router(application_router, prefix="/api/v1")
app.include_router(application_rule_router, prefix="/api/v1")
app.include_router(application_paper_router, prefix="/api/v1")
app.include_router(application_applicant_router, prefix="/api/v1")
app.include_router(application_education_router, prefix="/api/v1")
app.include_router(application_work_activity_router, prefix="/api/v1")
app.include_router(application_certificate_router, prefix="/api/v1")
app.include_router(application_reward_router, prefix="/api/v1")
app.include_router(application_academic_degree_router, prefix="/api/v1")
app.include_router(application_relative_router, prefix="/api/v1")
app.include_router(application_property_router, prefix="/api/v1")
app.include_router(application_question_router, prefix="/api/v1")
app.include_router(application_answer_router, prefix="/api/v1")
app.include_router(application_attachment_router, prefix="/api/v1")
app.include_router(application_comment_router, prefix="/api/v1")
app.include_router(application_speaker_router, prefix="/api/v1")

# Profile Template Routers
app.include_router(education_router, prefix="/api/v1")
app.include_router(work_activity_router, prefix="/api/v1")
app.include_router(certificate_router, prefix="/api/v1")
app.include_router(reward_router, prefix="/api/v1")
app.include_router(academic_degree_router, prefix="/api/v1")
app.include_router(relative_router, prefix="/api/v1")

app.include_router(property_router, prefix="/api/v1")


# Attachment Routers
app.include_router(attachment_router, prefix="/api/v1")


# Generate Document Routers
app.include_router(generate_doc_router, prefix="/api/v1")


# CORS settings
allowed_origins = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else []
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if settings.IS_PRODUCTION else ["*"],    # Allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],    # Allows all HTTP methods
    allow_headers=["*"],    # Allows all headers
)
