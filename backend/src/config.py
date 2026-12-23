from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    BACKEND_PORT: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_INTERNAL_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    DB_POOL_SIZE: int
    DB_MAX_OVERFLOW: int
    AUTH_DB: str
    FORUM_DB: str
    LESSONS_DB: str
    ACHIEVEMENTS_DB: str

    MONGO_HOST: str
    MONGO_PORT: int
    MONGO_INTERNAL_PORT: int
    MONGO_USER: str
    MONGO_PASSWORD: str
    MONGO_DB: str

    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_INTERNAL_PORT: int
    REDIS_PASSWORD: str | None
    REDIS_DB: int

    RABBITMQ_HOST: str
    RABBITMQ_PORT: int
    RABBITMQ_USER: str
    RABBITMQ_PASS: str

    JWT_SECRET: str
    JWT_REFRESH_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    S3_ENDPOINT: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_BUCKET: str
    S3_SECURE: bool = False

    GROQ_API_KEY: str
    GROQ_API_URL: str

    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str

    RELAY_POLL_INTERVAL_SECONDS: int = 2
    RELAY_MAX_ATTEMPTS: int = 5

    def get_postgres_url(self, db_name: str) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_INTERNAL_PORT}/{db_name}"
        )

    def get_mongo_url(self) -> str:
        return (
            f"mongodb://{self.MONGO_USER}:{self.MONGO_PASSWORD}"
            f"@{self.MONGO_HOST}:{self.MONGO_INTERNAL_PORT}/{self.MONGO_DB}"
            f"?authSource=admin"
        )

    def get_redis_url(self) -> str:
        if getattr(self, "REDIS_PASSWORD", None):
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_INTERNAL_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_INTERNAL_PORT}/{self.REDIS_DB}"

    def get_rabbitmq_url(self) -> str:
        return (
            f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASS}"
            f"@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}/"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()