"""
Configuration management for the Twitter Clone backend.

This module provides centralized configuration using Pydantic Settings
with environment variable support and validation.
"""

from functools import lru_cache
from typing import Any, Dict, List, Optional

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "tinyposts"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, description="Enable debug mode")
    environment: str = Field(default="development", description="Environment name")
    
    # Server
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    reload: bool = Field(default=True, description="Enable auto-reload")
    
    # Database
    database_url: PostgresDsn = Field(
        default="postgresql://user:password@localhost:5432/twitter_clone",
        description="PostgreSQL database URL"
    )
    database_pool_size: int = Field(default=10, description="Database connection pool size")
    database_max_overflow: int = Field(default=20, description="Database max overflow")
    database_echo: bool = Field(default=False, description="Echo SQL queries")
    
    # Redis
    redis_url: RedisDsn = Field(
        default="redis://localhost:6379/0",
        description="Redis URL for caching and sessions"
    )
    redis_pool_size: int = Field(default=10, description="Redis connection pool size")
    
    # Security
    secret_key: str = Field(description="Secret key for JWT tokens")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="Access token expiry in minutes")
    refresh_token_expire_days: int = Field(default=7, description="Refresh token expiry in days")
    
    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000",
        description="Allowed CORS origins (comma-separated)"
    )
    cors_allow_credentials: bool = Field(default=True, description="Allow CORS credentials")
    cors_allow_methods: str = Field(
        default="GET,POST,PUT,DELETE,OPTIONS",
        description="Allowed CORS methods (comma-separated)"
    )
    cors_allow_headers: str = Field(
        default="*",
        description="Allowed CORS headers (comma-separated)"
    )
    
    # Google Cloud Storage
    google_cloud_project_id: str = Field(
        default="multiverseschool",
        description="Google Cloud project ID"
    )
    google_cloud_storage_bucket: str = Field(
        default="twitter-clone-media",
        description="Google Cloud Storage bucket name"
    )
    google_cloud_credentials_file: Optional[str] = Field(
        default=None,
        description="Path to Google Cloud credentials file"
    )
    
    # File Upload
    max_file_size: int = Field(default=10 * 1024 * 1024, description="Max file size in bytes (10MB)")
    allowed_file_types: str = Field(
        default="image/jpeg,image/png,image/gif,image/webp",
        description="Allowed file MIME types (comma-separated)"
    )
    upload_directory: str = Field(default="uploads", description="Local upload directory")
    
    # Email
    smtp_host: Optional[str] = Field(default=None, description="SMTP host")
    smtp_port: int = Field(default=587, description="SMTP port")
    smtp_username: Optional[str] = Field(default=None, description="SMTP username")
    smtp_password: Optional[str] = Field(default=None, description="SMTP password")
    smtp_use_tls: bool = Field(default=True, description="Use TLS for SMTP")
    from_email: str = Field(default="noreply@twitterclone.com", description="From email address")
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format (json or console)")
    log_file: Optional[str] = Field(default=None, description="Log file path")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, description="Rate limit requests per window")
    rate_limit_window: int = Field(default=3600, description="Rate limit window in seconds")
    
    # WebSocket
    websocket_ping_interval: int = Field(default=20, description="WebSocket ping interval in seconds")
    websocket_ping_timeout: int = Field(default=20, description="WebSocket ping timeout in seconds")
    
    # Content Moderation
    enable_content_moderation: bool = Field(default=True, description="Enable content moderation")
    moderation_api_key: Optional[str] = Field(default=None, description="Content moderation API key")
    
    # Search
    search_index_name: str = Field(default="twitter_clone_posts", description="Search index name")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        if not self.cors_origins.strip():
            return []
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
    
    @property
    def cors_allow_methods_list(self) -> List[str]:
        """Get CORS methods as a list."""
        if not self.cors_allow_methods.strip():
            return []
        return [method.strip() for method in self.cors_allow_methods.split(",") if method.strip()]
    
    @property
    def cors_allow_headers_list(self) -> List[str]:
        """Get CORS headers as a list."""
        if not self.cors_allow_headers.strip():
            return []
        if self.cors_allow_headers.strip() == "*":
            return ["*"]
        return [header.strip() for header in self.cors_allow_headers.split(",") if header.strip()]
    
    @property
    def allowed_file_types_list(self) -> List[str]:
        """Get allowed file types as a list."""
        if not self.allowed_file_types.strip():
            return []
        return [file_type.strip() for file_type in self.allowed_file_types.split(",") if file_type.strip()]
    
    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        """Validate that secret key is provided and has minimum length."""
        if not value:
            raise ValueError("Secret key must be provided")
        if len(value) < 32:
            raise ValueError("Secret key must be at least 32 characters long")
        return value
    
    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: PostgresDsn) -> PostgresDsn:
        """Validate database URL."""
        if not value:
            raise ValueError("Database URL must be provided")
        return value
    
    @field_validator("redis_url")
    @classmethod
    def validate_redis_url(cls, value: RedisDsn) -> RedisDsn:
        """Validate Redis URL."""
        if not value:
            raise ValueError("Redis URL must be provided")
        return value
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
