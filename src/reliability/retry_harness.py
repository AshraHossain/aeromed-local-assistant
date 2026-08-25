"""
Retry harness for validation failures.

Implements structured retry logic: on ValidationError, inject error details
into a correction prompt and retry. After max retries, fall back to a stricter
template. All attempts are recorded to DuckDB for telemetry.
"""

import asyncio
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError

from src.inference.client import OllamaClient
from src.logging_setup import get_logger
from src.reliability.telemetry import InferenceAttempt, TelemetryStore

logger = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)


@dataclass
class RetryResult:
    """
    Result of a retry harness execution.

    Attributes:
        output: Validated output object, or None if all retries failed.
        attempt_count: Number of attempts made.
        success: Whether validation succeeded.
        attempts: List of attempt records for telemetry.
        total_latency_ms: Total time spent across all attempts.
        final_error: Last error message if validation failed.
    """

    output: Optional[BaseModel]
    attempt_count: int
    success: bool
    attempts: list[InferenceAttempt]
    total_latency_ms: float
    final_error: Optional[str] = None


class RetryHarness:
    """
    Retry harness for structured output validation.

    Orchestrates multiple inference attempts with error recovery. On validation
    failure, extracts error details and injects them into a correction prompt
    for the next attempt.

    Attributes:
        client: OllamaClient instance for inference.
        telemetry: TelemetryStore for recording attempts.
        max_attempts: Maximum retry attempts (default 3).
        model: Model name for logging.
        quantization: Quantization level for telemetry.
    """

    def __init__(
        self,
        client: OllamaClient,
        telemetry: TelemetryStore,
        max_attempts: int = 3,
        model: str = "default",
        quantization: str = "unknown",
    ) -> None:
        """
        Initialize retry harness.

        Args:
            client: OllamaClient for inference.
            telemetry: TelemetryStore for recording.
            max_attempts: Max retry attempts.
            model: Model name for telemetry.
            quantization: Quantization level for telemetry.
        """
        self.client = client
        self.telemetry = telemetry
        self.max_attempts = max_attempts
        self.model = model
        self.quantization = quantization

    async def execute(
        self,
        schema: Type[T],
        prompt: str,
        stricter_prompt: Optional[str] = None,
    ) -> RetryResult:
        """
        Execute retry harness with validation and error recovery.

        Attempts inference up to max_attempts times. On ValidationError, injects
        error details into correction prompt and retries. After max regular
        attempts, tries stricter_prompt once if provided.

        Args:
            schema: Pydantic output schema.
            prompt: Initial prompt template.
            stricter_prompt: Alternative prompt for final fallback attempt.

        Returns:
            RetryResult with output and attempt history.
        """
        attempts: list[InferenceAttempt] = []
        output: Optional[T] = None
        final_error: Optional[str] = None
        start_time = time.time()

        for attempt_num in range(1, self.max_attempts + 1):
            attempt_start = time.time()

            try:
                logger.info(
                    "retry_attempt_starting",
                    schema=schema.__name__,
                    attempt=attempt_num,
                    max=self.max_attempts,
                )

                # Call inference
                output = await self.client.generate_structured(
                    prompt=prompt,
                    output_schema=schema,
                    model=self.model,
                )

                # Success
                latency_ms = (time.time() - attempt_start) * 1000
                attempt_record = InferenceAttempt(
                    timestamp=datetime.utcnow().isoformat(),
                    model=self.model,
                    quantization=self.quantization,
                    schema_name=schema.__name__,
                    attempt_number=attempt_num,
                    latency_ms=latency_ms,
                    tokens_in=len(prompt.split()),  # Rough estimate
                    tokens_out=len(str(output).split()),  # Rough estimate
                    validation_outcome="success",
                    error_message=None,
                )
                attempts.append(attempt_record)
                self.telemetry.record_attempt(attempt_record)

                total_latency = (time.time() - start_time) * 1000
                logger.info(
                    "retry_success",
                    schema=schema.__name__,
                    attempt=attempt_num,
                    latency_ms=latency_ms,
                    total_latency_ms=total_latency,
                )

                return RetryResult(
                    output=output,
                    attempt_count=attempt_num,
                    success=True,
                    attempts=attempts,
                    total_latency_ms=total_latency,
                )

            except ValidationError as e:
                latency_ms = (time.time() - attempt_start) * 1000
                error_str = str(e)
                final_error = error_str

                logger.warning(
                    "retry_validation_error",
                    schema=schema.__name__,
                    attempt=attempt_num,
                    error=error_str,
                )

                attempt_record = InferenceAttempt(
                    timestamp=datetime.utcnow().isoformat(),
                    model=self.model,
                    quantization=self.quantization,
                    schema_name=schema.__name__,
                    attempt_number=attempt_num,
                    latency_ms=latency_ms,
                    tokens_in=len(prompt.split()),
                    tokens_out=0,
                    validation_outcome="validation_error",
                    error_message=error_str[:500],  # Truncate for storage
                )
                attempts.append(attempt_record)
                self.telemetry.record_attempt(attempt_record)

                # If not last attempt, inject error into prompt and retry
                if attempt_num < self.max_attempts:
                    prompt = self._correction_prompt(prompt, error_str, schema)

            except Exception as e:
                latency_ms = (time.time() - attempt_start) * 1000
                error_str = str(e)
                final_error = error_str

                logger.error(
                    "retry_http_error",
                    schema=schema.__name__,
                    attempt=attempt_num,
                    error=error_str,
                )

                attempt_record = InferenceAttempt(
                    timestamp=datetime.utcnow().isoformat(),
                    model=self.model,
                    quantization=self.quantization,
                    schema_name=schema.__name__,
                    attempt_number=attempt_num,
                    latency_ms=latency_ms,
                    tokens_in=len(prompt.split()),
                    tokens_out=0,
                    validation_outcome="http_error",
                    error_message=error_str[:500],
                )
                attempts.append(attempt_record)
                self.telemetry.record_attempt(attempt_record)

                # Exponential backoff before retry
                if attempt_num < self.max_attempts:
                    await asyncio.sleep(2 ** (attempt_num - 1))

        # Final fallback: try stricter prompt if provided
        if stricter_prompt and not output:
            attempt_start = time.time()
            attempt_num = self.max_attempts + 1

            try:
                logger.info(
                    "retry_fallback_attempt",
                    schema=schema.__name__,
                )

                output = await self.client.generate_structured(
                    prompt=stricter_prompt,
                    output_schema=schema,
                    model=self.model,
                )

                latency_ms = (time.time() - attempt_start) * 1000
                attempt_record = InferenceAttempt(
                    timestamp=datetime.utcnow().isoformat(),
                    model=self.model,
                    quantization=self.quantization,
                    schema_name=schema.__name__,
                    attempt_number=attempt_num,
                    latency_ms=latency_ms,
                    tokens_in=len(stricter_prompt.split()),
                    tokens_out=len(str(output).split()),
                    validation_outcome="success",
                    error_message=None,
                )
                attempts.append(attempt_record)
                self.telemetry.record_attempt(attempt_record)

                total_latency = (time.time() - start_time) * 1000
                logger.info(
                    "retry_fallback_success",
                    schema=schema.__name__,
                    latency_ms=latency_ms,
                )

                return RetryResult(
                    output=output,
                    attempt_count=attempt_num,
                    success=True,
                    attempts=attempts,
                    total_latency_ms=total_latency,
                )

            except Exception as e:
                latency_ms = (time.time() - attempt_start) * 1000
                error_str = str(e)
                final_error = error_str

                logger.error(
                    "retry_fallback_failed",
                    schema=schema.__name__,
                    error=error_str,
                )

                attempt_record = InferenceAttempt(
                    timestamp=datetime.utcnow().isoformat(),
                    model=self.model,
                    quantization=self.quantization,
                    schema_name=schema.__name__,
                    attempt_number=attempt_num,
                    latency_ms=latency_ms,
                    tokens_in=len(stricter_prompt.split()),
                    tokens_out=0,
                    validation_outcome="validation_error",
                    error_message=error_str[:500],
                )
                attempts.append(attempt_record)
                self.telemetry.record_attempt(attempt_record)

        # All attempts exhausted
        total_latency = (time.time() - start_time) * 1000
        logger.error(
            "retry_exhausted",
            schema=schema.__name__,
            attempts=len(attempts),
            final_error=final_error,
        )

        return RetryResult(
            output=None,
            attempt_count=len(attempts),
            success=False,
            attempts=attempts,
            total_latency_ms=total_latency,
            final_error=final_error,
        )

    def _correction_prompt(
        self,
        original_prompt: str,
        error: str,
        schema: Type[BaseModel],
    ) -> str:
        """
        Construct correction prompt with error details injected.

        Args:
            original_prompt: Original prompt.
            error: Validation error message.
            schema: Output schema for reference.

        Returns:
            Revised prompt with error guidance.
        """
        return f"""{original_prompt}

VALIDATION FAILED WITH ERROR:
{error}

Please review the required output format:
{schema.model_json_schema()}

Retry: Generate output that strictly matches the schema above."""
