"""
Application configuration using Pydantic Settings.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/deribit"
    database_url_sync: str = "postgresql://postgres:postgres@localhost:5432/deribit"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Deribit API
    deribit_api_url: str = "https://www.deribit.com/api/v2"
    
    # Application
    debug: bool = False
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
