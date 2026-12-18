"""Settings read from environment variables (or a local .env file)."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    database_url: str = "postgresql+psycopg://aintrace:change-me@localhost:5433/aintrace"
    # Comma-separated list of sites allowed to call the API from a browser
    cors_origins: str = "http://localhost:3000"
    # Uploaded Gazette PDFs, each named by its SHA-256 hash
    pdf_store_dir: Path = REPO_ROOT / "data" / "pdfs"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
