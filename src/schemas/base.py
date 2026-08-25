"""
Base schema for all task outputs.

All task-specific output schemas inherit from TaskOutput and add a confidence
field and optional source_span tracking for traceability.
"""

from typing import Optional

from pydantic import BaseModel, Field


class TaskOutput(BaseModel):
    """
    Base class for all structured output schemas in AeroMed.

    Every task output (aviation, healthcare, etc.) inherits from this class
    to ensure consistent telemetry and validation tracking.

    Attributes:
        confidence: Float between 0.0 and 1.0 indicating model confidence
                   in the output. Used to identify borderline cases for review.
        source_span: Optional slice of input text the output was derived from.
                    Enables traceability and debugging of model decisions.
    """

    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score between 0.0 and 1.0",
    )
    source_span: Optional[str] = Field(
        default=None,
        description="Original input text span this output was derived from",
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "examples": [
                {
                    "confidence": 0.95,
                    "source_span": "Engine overhaul required per AD-2024-001",
                }
            ]
        }
