from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    upload_dir: str = str(BASE_DIR / "uploads")
    export_dir: str = str(BASE_DIR / "exports")
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/tableau_extractor"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
