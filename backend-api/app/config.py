"""Configuration management for backend API."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = "Road Detection API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str
    database_echo: bool = False
    
    # Azure Storage
    azure_storage_account_name: str
    azure_storage_container_name: str = "detections"
    azure_storage_connection_string: str | None = None
    
    # Azure AD Authentication
    azure_ad_tenant_id: str
    azure_ad_client_id: str
    azure_ad_client_secret: str | None = None
    
    # External Ticketing System (optional)
    ticketing_api_url: str = "https://api.ticketing-system.com/v1"
    ticketing_api_key: str = ""
    
    # Application Insights
    applicationinsights_connection_string: str | None = None
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Pagination
    default_page_size: int = 20
    max_page_size: int = 100
    
    # Detection settings
    deduplication_radius_meters: int = 50
    deduplication_window_days: int = 7
    min_confidence_threshold: float = 0.65
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
