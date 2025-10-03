from fastapi import FastAPI
from src.apps.application.endpoints import router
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


app.include_router(router, prefix="/api/v1")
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


@app.get("/")
async def root():
    return {"message": "Hello, FastAPI with PostgreSQL, JWT, and API Versioning!"}