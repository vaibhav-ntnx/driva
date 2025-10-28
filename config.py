"""
Configuration Module
Centralized configuration management for the DRIVA application
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "DRIVA Chatbot API"
    app_version: str = "1.0.0"
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    app_env: str = os.getenv("APP_ENV", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # AI Provider Selection (together_ai or nai)
    ai_provider: str = os.getenv("AI_PROVIDER", "together_ai")
    
    # Together AI
    together_ai_api_key: str = os.getenv("TOGETHER_AI_API_KEY", "")
    together_ai_base_url: str = os.getenv("TOGETHER_AI_BASE_URL", "https://api.together.xyz/v1")
    together_ai_model: str = os.getenv("TOGETHER_AI_MODEL", "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo")
    
    # NAI (Nutanix AI)
    nai_api_key: str = os.getenv("NAI_API_KEY", "")
    nai_base_url: str = os.getenv("NAI_BASE_URL", "https://nai-dre.beta.p10y.ntnxdpro.com/api/v1")
    nai_model: str = os.getenv("NAI_MODEL", "llama-70b-4b-objects")
    
    # V4 API
    v4_api_base_url: str = os.getenv("V4_API_BASE_URL", "http://localhost:8080/api/v4")
    v4_api_key: str = os.getenv("V4_API_KEY", "")
    v4_username: str = os.getenv("V4_USERNAME", "admin")
    v4_password: str = os.getenv("V4_PASSWORD", "")
    
    # CORS
    cors_origins_raw: str = os.getenv("CORS_ORIGINS", "http://localhost:3000")
    
    @property
    def cors_origins(self) -> List[str]:
        """Parse CORS origins from environment variable"""
        return [origin.strip() for origin in self.cors_origins_raw.split(",")]
    
    # Session
    session_secret_key: str = os.getenv("SESSION_SECRET_KEY", "change-me-in-production")
    session_timeout: int = int(os.getenv("SESSION_TIMEOUT", "3600"))
    
    # Database (optional)
    database_url: str = os.getenv("DATABASE_URL", "")
    
    # Redis (optional)
    redis_url: str = os.getenv("REDIS_URL", "")
    
    # Security Settings
    security_enabled: bool = os.getenv("SECURITY_ENABLED", "true").lower() == "true"
    encryption_key: str = os.getenv("ENCRYPTION_KEY", "")
    session_timeout: int = int(os.getenv("SESSION_TIMEOUT", "3600"))
    monitoring_enabled: bool = os.getenv("MONITORING_ENABLED", "true").lower() == "true"
    audit_logging_enabled: bool = os.getenv("AUDIT_LOGGING_ENABLED", "true").lower() == "true"
    approval_timeout: int = int(os.getenv("APPROVAL_TIMEOUT", "3600"))
    emergency_auto_suspend: bool = os.getenv("EMERGENCY_AUTO_SUSPEND", "true").lower() == "true"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings

