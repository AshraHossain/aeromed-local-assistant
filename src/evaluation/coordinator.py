"""
Evaluation coordinator - abstraction layer for benchmarking and evaluation.

This module provides a clean abstraction between the Evaluation layer and the
core AeroMed system, maintaining proper architectural separation and enabling
extensibility without modifying evaluation code.

The coordinator pattern:
1. Accepts evaluation requests without knowing about specific verticals
2. Routes to appropriate vertical analyzer
3. Returns results in uniform format
4. Insulates evaluation from vertical implementation details
"""

from typing import Any

from src.inference.client import OllamaClient
from src.logging_setup import get_logger
from src.reliability.retry_harness import RetryResult
from src.reliability.telemetry import TelemetryStore
from src.verticals.aviation.tasks import AviationAnalyzer
from src.verticals.healthcare.tasks import HealthcareAnalyzer

logger = get_logger(__name__)


class EvaluationCoordinator:
    """
    Coordinate evaluation tasks across all verticals.

    Provides a unified interface for evaluation, benchmarking, and testing
    without exposing individual analyzer implementations or lower-layer details.

    This maintains the 4-layer architecture:
    - Layer 1 (Application): Vertical analyzers (Aviation, Healthcare)
    - Layer 2 (Reliability): Retry harness, telemetry
    - Layer 3 (Inference): Ollama client
    - Layer 4 (Evaluation): This coordinator

    Evaluation only imports from this module, not from lower layers.
    """

    def __init__(
        self,
        ollama_base_url: str = "http://localhost:11434",
        model: str = "llama2",
        quantization: str = "Q4_K_M",
    ) -> None:
        """
        Initialize evaluation coordinator.

        Args:
            ollama_base_url: Ollama server URL.
            model: Model name to use.
            quantization: Quantization level for telemetry.
        """
        self.model = model
        self.quantization = quantization

        # Initialize infrastructure (only this module knows about layers below)
        self.client = OllamaClient(
            base_url=ollama_base_url,
            model=model,
            temperature=0.0,
            max_tokens=500,
            timeout=120,
        )

        self.telemetry = TelemetryStore(db_path=":memory:")  # In-memory for evaluation

        # Initialize vertical analyzers (abstracted from evaluation)
        self.aviation = AviationAnalyzer(
            client=self.client,
            telemetry=self.telemetry,
            model=model,
            quantization=quantization,
        )

        self.healthcare = HealthcareAnalyzer(
            client=self.client,
            telemetry=self.telemetry,
            model=model,
            quantization=quantization,
        )

    async def run_aviation_task(
        self,
        task_name: str,
        input_data: str,
    ) -> RetryResult:
        """
        Run an aviation vertical task.

        Args:
            task_name: Name of the task (extract_maintenance_log, analyze_ad_compliance, etc.)
            input_data: Input data for the task.

        Returns:
            RetryResult with task output.

        Raises:
            ValueError: If task_name is not recognized.
        """
        logger.info("aviation_task_start", task=task_name, model=self.model)

        if task_name == "extract_maintenance_log":
            result = await self.aviation.extract_maintenance_log(input_data)
        elif task_name == "analyze_fleet_compliance":
            result = await self.aviation.analyze_fleet_compliance(input_data)
        elif task_name == "analyze_ad_compliance":
            result = await self.aviation.analyze_ad_compliance(input_data)
        elif task_name == "analyze_incident_report":
            result = await self.aviation.analyze_incident_report(input_data)
        else:
            raise ValueError(f"Unknown aviation task: {task_name}")

        logger.info(
            "aviation_task_complete",
            task=task_name,
            success=result.success,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def run_healthcare_task(
        self,
        task_name: str,
        input_data: str,
    ) -> RetryResult:
        """
        Run a healthcare vertical task.

        Args:
            task_name: Name of the task (extract_medication, interpret_lab_results, etc.)
            input_data: Input data for the task.

        Returns:
            RetryResult with task output.

        Raises:
            ValueError: If task_name is not recognized.
        """
        logger.info("healthcare_task_start", task=task_name, model=self.model)

        if task_name == "extract_medication":
            result = await self.healthcare.extract_medication(input_data)
        elif task_name == "summarize_clinical_note":
            result = await self.healthcare.summarize_clinical_note(input_data)
        elif task_name == "extract_discharge_instructions":
            result = await self.healthcare.extract_discharge_instructions(input_data)
        elif task_name == "interpret_lab_results":
            result = await self.healthcare.interpret_lab_results(input_data)
        elif task_name == "assess_patient_risk":
            result = await self.healthcare.assess_patient_risk(input_data)
        else:
            raise ValueError(f"Unknown healthcare task: {task_name}")

        logger.info(
            "healthcare_task_complete",
            task=task_name,
            success=result.success,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def close(self) -> None:
        """Clean up resources."""
        await self.client.close()

    def get_telemetry_stats(self) -> dict[str, Any]:
        """
        Get aggregated telemetry statistics.

        Returns:
            Dictionary with success rates, latencies, etc.
        """
        try:
            rates = self.telemetry.get_success_rate_by_model()
            return {"success_rates": rates}
        except Exception as e:
            logger.error("telemetry_stats_error", error=str(e))
            return {"success_rates": {}}
