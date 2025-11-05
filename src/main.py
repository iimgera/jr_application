from fastapi import FastAPI
from src.apps.application.endpoints.application import router as application_router
from src.apps.application.endpoints.application_rule import router as application_rule_router
from src.apps.application.endpoints.application_paper import router as application_paper_router
from src.apps.generate_document.endpoints import generate_doc_router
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


app.include_router(application_router, prefix="/api/v1")
app.include_router(application_rule_router, prefix="/api/v1")
app.include_router(application_paper_router, prefix="/api/v1")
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
