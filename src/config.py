"""
Configuration management for AeroMed Local Assistant.

Uses Pydantic Settings with environment variable support. All settings are
prefixed with AEROMED_ for namespacing.
"""

from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application configuration from environment variables.

    Attributes:
        ollama_base_url: URL of Ollama inference server.
        ollama_timeout_seconds: Request timeout in seconds.
        default_model: Default Ollama model for inference.
        retry_max_attempts: Max retry attempts for validation failures.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR).
        duckdb_path: Path to DuckDB telemetry database.
        temperature: Model sampling temperature (0.0-1.0).
        max_tokens: Maximum tokens in model response.
    """

    ollama_base_url: str = "http://localhost:11434"
    ollama_timeout_seconds: int = 300
    default_model: str = "llama2"
    retry_max_attempts: int = 3
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    duckdb_path: str = "./telemetry.duckdb"
    temperature: float = 0.0
    max_tokens: int = 512

    class Config:
        """Pydantic settings configuration."""

        env_prefix = "AEROMED_"
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings singleton
settings = Settings()
