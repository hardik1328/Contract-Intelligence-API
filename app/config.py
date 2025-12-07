from pydantic_settings import BaseSettings
import os
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "Contract Intelligence API"
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    # When True the app will not call OpenAI and will return mock responses.
    mock_mode: bool = os.getenv("MOCK_MODE", "false").lower() in ("1", "true", "yes")
    database_url: str = "sqlite:///./contracts.db"
    upload_dir: str = "./uploads"
    vectorstore_dir: str = "./vectorstore"
    log_level: str = "INFO"
    webhook_timeout: int = 30
    max_upload_size_mb: int = 50
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

# Ensure directories exist
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.vectorstore_dir).mkdir(parents=True, exist_ok=True)
