from pydantic import EmailStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    postgres_password: str
    jwt_secret: str = Field(min_length=32)
    admin_email: EmailStr
    admin_password: str = Field(min_length=8)
    minio_root_user: str
    minio_root_password: str
    s3_bucket: str = "labs"
    s3_public_url: str = "http://localhost:9010"
    cors_origins: list[str] = []

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+asyncpg", "clinic", self.postgres_password, "db", database="clinic"
        )


settings = Settings()
