from fastapi import FastAPI
from src.apps.application.endpoints import router
from src.core.config import settings


if settings.IS_PRODUCTION:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
else:
    app = FastAPI(
        title="User Service API",
        version="1.0",
        description="Backend API for Application Service",
    )


app.include_router(router, prefix="/api/v1")
