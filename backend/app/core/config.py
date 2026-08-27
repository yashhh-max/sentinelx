"""
Application Configuration and Settings Management for SentinelX.
Handles environment variables, default paths, and provider parameters.
"""

from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global system configuration."""
    
    PROJECT_NAME: str = "SentinelX"
    VERSION: str = "1.0.0-alpha"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    DEMO_MODE: bool = True
    
    # API & CORS
    API_V1_STR: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ]
    
    # Database
    # Default to local async SQLite for friction-free dev/demo; PostgreSQL for production
    DATABASE_URL: str = "sqlite+aiosqlite:///./sentinelx.db"
    
    # LLM Provider: 'nvidia', 'openai', 'lyzr', 'local'
    LLM_PROVIDER: str = "nvidia"
    
    # NVIDIA Nemotron Configuration
    # Official base URL: https://integrate.api.nvidia.com/v1
    # Model: nvidia/nemotron-3-ultra-550b-a55b
    NVIDIA_API_KEY: Optional[str] = None
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "nvidia/nemotron-3-ultra-550b-a55b"
    
    # OpenAI Provider Configuration (Fallback)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"
    
    # Lyzr Provider Configuration (Optional)
    LYZR_API_KEY: Optional[str] = None
    
    # Security & RBAC
    SECRET_KEY: str = "sentinelx_dev_secret_key_change_in_production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    ALGORITHM: str = "HS256"
    
    # Sanitization Regex List
    SENSITIVE_PATTERNS: List[str] = [
        r"(?i)(password|secret|key|token|community|auth-key)\s+([^\s\r\n]+)",
        r"(?i)(enable\s+secret\s+\d+\s+)([^\s\r\n]+)",
        r"(?i)(pre-shared-key\s+)([^\s\r\n]+)",
        r"(?i)(snmp-server\s+community\s+)([^\s\r\n]+)",
    ]

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)


settings = Settings()
