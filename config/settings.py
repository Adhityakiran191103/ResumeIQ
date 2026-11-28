
# ==========================================================
# ResumeIQ - APPLICATION CONFIGURATION
# File: config/settings.py
# Purpose: Centralize application configuration.
# ==========================================================

# Import Path to construct a reliable project-root path.
from pathlib import Path

# Import BaseSettings to read and validate environment variables.
from pydantic_settings import BaseSettings, SettingsConfigDict


# ----------------------------------------------------------
# SECTION 1: Identify the project root directory
# ----------------------------------------------------------

# settings.py is inside config/.
# Its parent is config/, and its parent's parent is ResumeIQ/.
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# ----------------------------------------------------------
# SECTION 2: Define application settings
# ----------------------------------------------------------

class Settings(BaseSettings):

    # Application information
    app_name: str = "ResumeIQ"
    app_env: str = "development"
    debug: bool = True

    # Backend server configuration
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # Database configuration
    database_url: str = "sqlite:///./resumeiq.db"

    # Local AI configuration
    ai_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:1.7b"

    # Document upload configuration
    max_upload_size_mb: int = 10

    # ------------------------------------------------------
    # SECTION 3: Configure environment variable loading
    # ------------------------------------------------------

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# ----------------------------------------------------------
# SECTION 4: Create a reusable settings object
# ----------------------------------------------------------

# Other application modules can import this object
# instead of independently reading environment variables.

settings = Settings()
