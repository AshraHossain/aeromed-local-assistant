"""
Telemetry storage and retrieval using DuckDB.

Records all inference attempts with detailed metrics: latency, tokens, validation
outcomes, and error messages. Enables post-hoc analysis and benchmarking.
"""

from dataclasses import asdict, dataclass
from datetime import datetime as dt
from pathlib import Path
from typing import Any, Optional

import duckdb

from src.config import settings
from src.logging_setup import get_logger

logger = get_logger(__name__)


@dataclass
class InferenceAttempt:
    """
    Record of a single inference attempt.

    Attributes:
        timestamp: ISO 8601 timestamp of attempt.
        model: Model name used.
        quantization: Quantization level (e.g., Q4_K_M).
        schema_name: Pydantic schema name for output validation.
        attempt_number: Which attempt in the retry sequence (1, 2, 3, ...).
        latency_ms: Wall-clock time for inference in milliseconds.
        tokens_in: Input token count (estimated).
        tokens_out: Output token count (estimated).
        validation_outcome: "success", "validation_error", or "http_error".
        error_message: Error details if validation or HTTP failed.
    """

    timestamp: str
    model: str
    quantization: str
    schema_name: str
    attempt_number: int
    latency_ms: float
    tokens_in: int
    tokens_out: int
    validation_outcome: str
    error_message: Optional[str] = None


class TelemetryStore:
    """
    DuckDB-backed telemetry storage.

    Persists inference attempt records and enables aggregation for benchmarking.
    Automatically creates schema on first write.
    """

    def __init__(self, db_path: str = settings.duckdb_path) -> None:
        """
        Initialize telemetry store.

        Args:
            db_path: Path to DuckDB database file.
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: Optional[duckdb.DuckDBPyConnection] = None
        self._ensure_schema()

    def _get_connection(self) -> duckdb.DuckDBPyConnection:
        """
        Get or create DuckDB connection.

        Returns:
            DuckDB connection.
        """
        if self._conn is None:
            self._conn = duckdb.connect(str(self.db_path))
        return self._conn

    def _ensure_schema(self) -> None:
        """Create schema table if it doesn't exist."""
        conn = self._get_connection()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inference_attempts (
                timestamp VARCHAR NOT NULL,
                model VARCHAR NOT NULL,
                quantization VARCHAR NOT NULL,
                schema_name VARCHAR NOT NULL,
                attempt_number INTEGER NOT NULL,
                latency_ms DOUBLE NOT NULL,
                tokens_in INTEGER NOT NULL,
                tokens_out INTEGER NOT NULL,
                validation_outcome VARCHAR NOT NULL,
                error_message VARCHAR,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def record_attempt(self, attempt: InferenceAttempt) -> None:
        """
        Record an inference attempt.

        Args:
            attempt: InferenceAttempt data to persist.
        """
        conn = self._get_connection()
        data = asdict(attempt)
        try:
            conn.execute(
                """
                INSERT INTO inference_attempts (
                    timestamp, model, quantization, schema_name,
                    attempt_number, latency_ms, tokens_in, tokens_out,
                    validation_outcome, error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    data["timestamp"],
                    data["model"],
                    data["quantization"],
                    data["schema_name"],
                    data["attempt_number"],
                    data["latency_ms"],
                    data["tokens_in"],
                    data["tokens_out"],
                    data["validation_outcome"],
                    data["error_message"],
                ],
            )
            logger.info(
                "telemetry_recorded",
                model=attempt.model,
                schema=attempt.schema_name,
                attempt=attempt.attempt_number,
            )
        except Exception as e:
            logger.error("telemetry_record_failed", error=str(e))
            raise

    def get_attempts_by_schema(self, schema_name: str) -> list[dict[str, Any]]:
        """
        Retrieve all attempts for a given schema.

        Args:
            schema_name: Schema name to filter by.

        Returns:
            List of attempt records as dictionaries.
        """
        conn = self._get_connection()
        try:
            results = conn.execute(
                "SELECT * FROM inference_attempts WHERE schema_name = ?",
                [schema_name],
            ).fetchall()
            # Convert to list of dicts
            columns = [desc[0] for desc in conn.description]
            return [dict(zip(columns, row)) for row in results]
        except Exception as e:
            logger.error("telemetry_query_failed", error=str(e))
            raise

    def get_success_rate_by_model(self) -> dict[str, float]:
        """
        Calculate success rate by model.

        Returns:
            Dictionary mapping model names to success rates (0-1).
        """
        conn = self._get_connection()
        try:
            results = conn.execute(
                """
                SELECT model,
                       ROUND(SUM(CASE WHEN validation_outcome = 'success' THEN 1 ELSE 0 END)
                             * 100.0 / COUNT(*), 2) as success_rate
                FROM inference_attempts
                GROUP BY model
                """
            ).fetchall()
            return {row[0]: row[1] / 100 for row in results}
        except Exception as e:
            logger.error("telemetry_aggregation_failed", error=str(e))
            raise

    def export_to_parquet(self, output_path: str) -> None:
        """
        Export all records to Parquet for analysis.

        Args:
            output_path: Path to write parquet file.
        """
        conn = self._get_connection()
        try:
            conn.execute(
                f"COPY (SELECT * FROM inference_attempts) TO '{output_path}' (FORMAT PARQUET)"
            )
            logger.info("telemetry_exported", path=output_path)
        except Exception as e:
            logger.error("telemetry_export_failed", error=str(e))
            raise
