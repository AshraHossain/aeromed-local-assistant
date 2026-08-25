"""
Tests for telemetry storage and retrieval.

Verifies DuckDB persistence and query functionality.
"""

import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from src.reliability.telemetry import InferenceAttempt, TelemetryStore


class TestTelemetryStore:
    """Tests for DuckDB-backed telemetry storage."""

    @pytest.fixture
    def temp_db(self) -> Path:
        """Create a temporary database file path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.duckdb"
            yield db_path

    def test_record_attempt(self, temp_db: Path) -> None:
        """Test recording an inference attempt."""
        store = TelemetryStore(db_path=str(temp_db))

        attempt = InferenceAttempt(
            timestamp=datetime.utcnow().isoformat(),
            model="llama2",
            quantization="Q4_K_M",
            schema_name="MaintenanceLogExtraction",
            attempt_number=1,
            latency_ms=245.3,
            tokens_in=125,
            tokens_out=87,
            validation_outcome="success",
            error_message=None,
        )

        store.record_attempt(attempt)

        # Verify record was stored
        records = store.get_attempts_by_schema("MaintenanceLogExtraction")
        assert len(records) == 1
        assert records[0]["model"] == "llama2"
        assert records[0]["validation_outcome"] == "success"

    def test_get_attempts_by_schema(self, temp_db: Path) -> None:
        """Test querying attempts by schema."""
        store = TelemetryStore(db_path=str(temp_db))

        # Record multiple attempts with different schemas
        for i in range(3):
            attempt = InferenceAttempt(
                timestamp=datetime.utcnow().isoformat(),
                model="llama2",
                quantization="Q4_K_M",
                schema_name="MaintenanceLogExtraction",
                attempt_number=i + 1,
                latency_ms=200.0 + i * 10,
                tokens_in=100,
                tokens_out=50,
                validation_outcome="success",
            )
            store.record_attempt(attempt)

        for i in range(2):
            attempt = InferenceAttempt(
                timestamp=datetime.utcnow().isoformat(),
                model="mistral",
                quantization="Q4_K_M",
                schema_name="ClinicalNoteSummary",
                attempt_number=i + 1,
                latency_ms=300.0,
                tokens_in=150,
                tokens_out=100,
                validation_outcome="success",
            )
            store.record_attempt(attempt)

        # Query by schema
        maint_records = store.get_attempts_by_schema("MaintenanceLogExtraction")
        clinical_records = store.get_attempts_by_schema("ClinicalNoteSummary")

        assert len(maint_records) == 3
        assert len(clinical_records) == 2

    def test_get_success_rate_by_model(self, temp_db: Path) -> None:
        """Test aggregating success rates by model."""
        store = TelemetryStore(db_path=str(temp_db))

        # Record successful attempts for llama2
        for i in range(8):
            attempt = InferenceAttempt(
                timestamp=datetime.utcnow().isoformat(),
                model="llama2",
                quantization="Q4_K_M",
                schema_name="MaintenanceLogExtraction",
                attempt_number=1,
                latency_ms=200.0,
                tokens_in=100,
                tokens_out=50,
                validation_outcome="success",
            )
            store.record_attempt(attempt)

        # Record some failures for llama2
        for i in range(2):
            attempt = InferenceAttempt(
                timestamp=datetime.utcnow().isoformat(),
                model="llama2",
                quantization="Q4_K_M",
                schema_name="MaintenanceLogExtraction",
                attempt_number=1,
                latency_ms=200.0,
                tokens_in=100,
                tokens_out=0,
                validation_outcome="validation_error",
                error_message="Invalid format",
            )
            store.record_attempt(attempt)

        # Record all successful for mistral
        for i in range(5):
            attempt = InferenceAttempt(
                timestamp=datetime.utcnow().isoformat(),
                model="mistral",
                quantization="Q4_K_M",
                schema_name="MaintenanceLogExtraction",
                attempt_number=1,
                latency_ms=250.0,
                tokens_in=100,
                tokens_out=50,
                validation_outcome="success",
            )
            store.record_attempt(attempt)

        rates = store.get_success_rate_by_model()

        # llama2: 8/10 = 0.8, mistral: 5/5 = 1.0
        assert 0.78 <= rates.get("llama2", 0) <= 0.82
        assert rates.get("mistral", 0) == 1.0
