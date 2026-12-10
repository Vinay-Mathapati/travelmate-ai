import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent
_DEFAULT_SQLITE_PATH = (
    Path("/tmp/travelmate.db") if os.environ.get("VERCEL") else (BASE_DIR / "travelmate.db")
)


class Settings(BaseSettings):
    app_name: str = "TravelMate AI"
    database_url: str = f"sqlite:///{_DEFAULT_SQLITE_PATH.as_posix()}"
    sqlite_fallback_url: str = f"sqlite:///{_DEFAULT_SQLITE_PATH.as_posix()}"

    jwt_secret_key: str = "travelmate-ai-dev-secret-change-in-production-2026"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    google_maps_api_key: str = ""

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=[str(ROOT_DIR / ".env"), str(BASE_DIR / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
