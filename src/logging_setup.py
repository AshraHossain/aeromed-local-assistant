"""
Structured logging configuration using structlog.

Sets up JSON-formatted logs for all modules in src/. No print() calls in
production code — all logging goes through structlog.
"""

import json
import logging
from typing import Any

import structlog

from src.config import settings


def setup_logging() -> None:
    """
    Initialize structlog with JSON output format.

    Configures all loggers to output structured JSON, which is suitable for
    aggregation and analysis in production environments.
    """
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure stdlib logging
    logging.basicConfig(
        format="%(message)s",
        stream=None,
        level=getattr(logging, settings.log_level),
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """
    Get a structured logger instance.

    Args:
        name: Logger name, typically __name__.

    Returns:
        Structured logger bound to the module name.
    """
    return structlog.get_logger(name)


class LoggerMixin:
    """Mixin to provide structured logging to class instances."""

    @property
    def logger(self) -> structlog.BoundLogger:
        """Get logger for this class."""
        return get_logger(self.__class__.__module__)


def log_json(data: dict[str, Any], level: str = "info") -> None:
    """
    Log structured data as JSON.

    Args:
        data: Dictionary to log.
        level: Log level (info, debug, warning, error).
    """
    logger = get_logger("json")
    getattr(logger, level)(json.dumps(data))
