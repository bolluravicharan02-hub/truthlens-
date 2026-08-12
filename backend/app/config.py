from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            str(ROOT_DIR / ".env"),
            str(BACKEND_DIR / ".env"),
        ),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    database_url: str = "sqlite:///./truthlens.db"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    rate_limit: str = "20/minute"
    max_upload_mb: int = 8
    demo_mode: str = "auto"  # auto | always | never
    app_name: str = "TruthLens"
    serve_frontend: bool = True

    @property
    def frontend_dist(self) -> Path:
        return ROOT_DIR / "frontend" / "dist"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def gemini_enabled(self) -> bool:
        if self.demo_mode == "always":
            return False
        return bool(self.gemini_api_key and self.gemini_api_key not in {
            "your_gemini_api_key_here",
            "your_gemini_api_key",
        })

    @property
    def sqlalchemy_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        if url.startswith("sqlite") and ":///" in url and not url.startswith("sqlite:////"):
            # Resolve relative sqlite path against backend dir
            suffix = url.split("sqlite:///")[-1]
            if suffix.startswith("./") or not suffix.startswith("/"):
                abs_path = (BACKEND_DIR / suffix.lstrip("./")).resolve()
                return f"sqlite:///{abs_path}"
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
