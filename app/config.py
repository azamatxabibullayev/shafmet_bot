"""
Shafmet Bot - Konfiguratsiya
Barcha sozlamalar .env faylidan o'qiladi.
"""
from dataclasses import dataclass
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Telegram Bot ---
    BOT_TOKEN: str
    ADMIN_IDS: str = ""  # "123456789,987654321" - vergul orqali bir nechta admin

    # --- WebApp ---
    WEBAPP_HOST: str = "0.0.0.0"
    WEBAPP_PORT: int = 8000
    WEBAPP_URL: str = "https://example.com"  # VPS domeni / HTTPS shart (Telegram talabi)

    # --- PostgreSQL ---
    POSTGRES_USER: str = "shafmet"
    POSTGRES_PASSWORD: str = "shafmet"
    POSTGRES_DB: str = "shafmet_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    # --- JWT (webapp ichki sessiya tokeni uchun) ---
    JWT_SECRET: str = "change-me-please-very-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 kun

    # --- Do'kon manzili (kelajakda geolokatsiya uchun tayyor turadi) ---
    SHOP_LATITUDE: float = 41.311081
    SHOP_LONGITUDE: float = 69.279737
    SHOP_RADIUS_METERS: int = 150

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def admin_ids_list(self) -> list[int]:
        if not self.ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]


settings = Settings()
