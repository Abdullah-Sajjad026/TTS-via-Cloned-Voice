"""
Application configuration management.
"""
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Server Configuration
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")
    DEBUG: bool = Field(default=True, description="Debug mode")

    # Model Configuration
    MODEL_NAME: str = Field(
        default="tts_models/multilingual/multi-dataset/xtts_v2",
        description="XTTS model identifier"
    )
    MODEL_CACHE_DIR: Path = Field(
        default=Path("./.models"),
        description="Directory for cached models"
    )
    USE_GPU: bool = Field(default=True, description="Enable GPU acceleration")

    # Audio Configuration
    MAX_AUDIO_LENGTH_SECONDS: int = Field(
        default=30,
        description="Maximum synthesized audio length"
    )
    MIN_REFERENCE_AUDIO_SECONDS: int = Field(
        default=3,
        description="Minimum reference audio length"
    )
    MAX_REFERENCE_AUDIO_SECONDS: int = Field(
        default=30,
        description="Maximum reference audio length"
    )
    SUPPORTED_AUDIO_FORMATS: List[str] = Field(
        default=["wav", "mp3", "flac", "ogg"],
        description="Supported audio file formats"
    )

    # Upload Configuration
    UPLOAD_DIR: Path = Field(default=Path("./uploads"), description="Upload directory")
    OUTPUT_DIR: Path = Field(default=Path("./outputs"), description="Output directory")
    MAX_UPLOAD_SIZE_MB: int = Field(default=50, description="Max upload size in MB")

    # Performance
    ENABLE_STREAMING: bool = Field(default=False, description="Enable streaming inference")
    INFERENCE_TIMEOUT_SECONDS: int = Field(
        default=300,
        description="Timeout for inference operations"
    )

    # Supported Languages (XTTS-v2)
    SUPPORTED_LANGUAGES: List[str] = Field(
        default=[
            "en", "es", "fr", "de", "it", "pt", "pl", "tr",
            "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko", "hi"
        ],
        description="Supported language codes"
    )

    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create necessary directories
        self.MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
