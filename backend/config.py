import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    database_url: str = "sqlite+aiosqlite:///./geo_auditor.db"
    secret_key: str = "change-me"
    headless_browser: bool = True
    chrome_driver_path: str = ""
    reports_dir: str = "./reports"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

os.makedirs(settings.reports_dir, exist_ok=True)
