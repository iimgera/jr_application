from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    IS_PRODUCTION: bool = False
    REFERENCE_API_BASE: str = "http://localhost:8080/api/v1/reference"

    ESI_SERVICE_URL: str

    class Config:
        env_file = ".env"


settings = Settings()
