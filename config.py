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
    
    # Together AI
    together_ai_api_key: str = os.getenv("TOGETHER_AI_API_KEY", "")
    together_ai_base_url: str = os.getenv("TOGETHER_AI_BASE_URL", "https://api.together.xyz/v1")
    together_ai_model: str = os.getenv("TOGETHER_AI_MODEL", "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo")
    
    # V4 API
    v4_api_base_url: str = os.getenv("V4_API_BASE_URL", "http://localhost:8080/api/v4")
    v4_api_key: str = os.getenv("V4_API_KEY", "")
    
    # CORS
    cors_origins: List[str] = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    
    # Session
    session_secret_key: str = os.getenv("SESSION_SECRET_KEY", "change-me-in-production")
    session_timeout: int = int(os.getenv("SESSION_TIMEOUT", "3600"))
    
    # Database (optional)
    database_url: str = os.getenv("DATABASE_URL", "")
    
    # Redis (optional)
    redis_url: str = os.getenv("REDIS_URL", "")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings

