from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str = ""
    super_admin_id: int = 0
    database_url: str = "sqlite+aiosqlite:///./storage/database.sqlite3"
    redis_url: str = "redis://localhost:6379/0"
    bot_name: str = "AI TABRIK BOT"
    bot_username: str = ""
    storage_path: str = "storage"
    log_level: str = "INFO"
    premium_enabled: bool = True
    tts_enabled: bool = True
    video_enabled: bool = True
    telegram_provider_token: str = ""
    max_upload_mb: int = 50
    free_daily_limit: int = 5
    premium_daily_limit: int = 100

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
