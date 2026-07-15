from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


API_DIRECTORY = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "Enterprise AI Knowledge Platform"
    app_environment: str = "development"
    app_version: str = "0.2.0"
    debug: bool = False
    api_prefix: str = "/api/v1"

    document_storage_path: Path = API_DIRECTORY / "storage" / "documents"
    maximum_upload_size_mb: int = 10
    allowed_document_extensions: str = ".pdf,.docx,.txt,.md"

    model_config = SettingsConfigDict(
        env_file=API_DIRECTORY / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("maximum_upload_size_mb")
    @classmethod
    def validate_maximum_upload_size(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Maximum upload size must be greater than zero.")

        return value

    @property
    def maximum_upload_size_bytes(self) -> int:
        """Return the maximum upload size expressed in bytes."""

        return self.maximum_upload_size_mb * 1024 * 1024

    @property
    def allowed_extensions(self) -> set[str]:
        """Return normalised permitted document extensions."""

        return {
            extension.strip().lower()
            for extension in self.allowed_document_extensions.split(",")
            if extension.strip()
        }


@lru_cache
def get_settings() -> Settings:
    """Return a cached application settings object."""

    return Settings()