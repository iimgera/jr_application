from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str = "asdfjaklsdjklj123j1kl2j3kljksdjal"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    IS_PRODUCTION: bool = False
    # REFERENCE_API_BASE: str = "http://localhost:8080/api/v1/reference"
    REFERENCE_API_BASE: str = "http://10.77.58.47:8001/api/v1/reference"
    USER_SERVICE_API: str = "http://10.2.10.63:8000/api/v1"
    FILE_STORAGE_URL: str = "http://10.2.244.52:8005"

    ESI_SERVICE_URL: str
    RABBITMQ_URL: str = "amqp://guest:guest@localhost/"

    class Config:
        env_file = ".env"


settings = Settings()
