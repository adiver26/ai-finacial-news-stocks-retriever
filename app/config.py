"""Configuration settings for the application."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/news.db")
    faiss_index_path: str = os.getenv("FAISS_INDEX_PATH", "./data/faiss_index")
    
    # Polling
    polling_interval_seconds: int = int(os.getenv("POLLING_INTERVAL_SECONDS", "5"))
    polling_batch_size: int = int(os.getenv("POLLING_BATCH_SIZE", "5"))
    
    # Models
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    spacy_model: str = os.getenv("SPACY_MODEL", "en_core_web_sm")
    
    # Thresholds
    similarity_threshold: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.85"))
    
    # API
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = base_dir / "data"
    mock_news_path: Path = base_dir / "app" / "data" / "mock_news.json"
    
    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()

# Ensure data directory exists
settings.data_dir.mkdir(parents=True, exist_ok=True)
