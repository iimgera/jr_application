from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.apps.application.endpoints import router
from src.core.config import settings


if settings.IS_PRODUCTION:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
else:
    app = FastAPI(
        title="Application Service API",
        version="1.0",
        description="Backend API for Application Service",
    )


app.include_router(router, prefix="/api/v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # можно заменить на список доменов
    allow_credentials=True,
    allow_methods=["*"],  # ["GET", "POST", "PUT", "DELETE"]
    allow_headers=["*"],  # ["Content-Type", "Authorization"]
)
