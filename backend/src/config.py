import os
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AlphaMat"
    APP_DEBUG: bool = False

    DATABASE_URL: str = Field(..., description="Строка подключения к PostgreSQL. docker_compose перезапишет поле через .env")
    SESSION_TTL_SECONDS: int = 3600

    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    DB_POOL_TIMEOUT: int = 30.0
    DB_POOL_RECYCLE: int = 3600

    RETRY_AFTER_POOL: int = 1
    RETRY_AFTER_DB: int = 5 

    S3_ENDPOINT: str
    S3_SECRET_KEY: str
    S3_SECRET_ACCESS: str
    S3_BUCKET: str
    S3_SECURE: str

    ATTACHMENT_MAX_BYTES: int = 10_485_760
    ATTACHMENT_MAX_PIXELS: int = 40_000_000

    SECRET_KEY: str
    REFRESH_SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


settings = Settings()