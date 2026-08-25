"""
Healthcare clinical note analysis tasks.

High-level task interface for clinical note processing. Wraps the retry harness
and inference layer.
"""

from src.inference.client import OllamaClient
from src.logging_setup import get_logger
from src.reliability.retry_harness import RetryHarness, RetryResult
from src.reliability.telemetry import TelemetryStore
from src.schemas.healthcare import (
    ClinicalNoteSummary,
    DischargeInstructions,
    LabResultsInterpretation,
    MedicationExtraction,
    PatientRiskAssessment,
)
from src.verticals.healthcare.prompts import (
    CLINICAL_NOTE_SUMMARY_PROMPT,
    CLINICAL_NOTE_SUMMARY_STRICTER,
    DISCHARGE_INSTRUCTIONS_PROMPT,
    DISCHARGE_INSTRUCTIONS_STRICTER,
    LAB_RESULTS_INTERPRETATION_PROMPT,
    LAB_RESULTS_INTERPRETATION_STRICTER,
    MEDICATION_EXTRACTION_PROMPT,
    MEDICATION_EXTRACTION_STRICTER,
    PATIENT_RISK_ASSESSMENT_PROMPT,
    PATIENT_RISK_ASSESSMENT_STRICTER,
)

logger = get_logger(__name__)


class HealthcareAnalyzer:
    """
    Healthcare clinical note analysis interface.

    Provides high-level methods for medication extraction, clinical summaries,
    and discharge instruction extraction. All analysis is performed locally.

    Attributes:
        client: OllamaClient for inference.
        harness: RetryHarness for validation and retry.
    """

    def __init__(
        self,
        client: OllamaClient,
        telemetry: TelemetryStore,
        model: str = "llama2",
        quantization: str = "Q4_K_M",
    ) -> None:
        """
        Initialize healthcare analyzer.

        Args:
            client: OllamaClient instance.
            telemetry: TelemetryStore for recording attempts.
            model: Model name to use.
            quantization: Quantization level for telemetry.
        """
        self.client = client
        self.harness = RetryHarness(
            client=client,
            telemetry=telemetry,
            max_attempts=3,
            model=model,
            quantization=quantization,
        )

    async def extract_medication(
        self,
        clinical_note: str,
    ) -> RetryResult:
        """
        Extract medication information from a clinical note.

        Args:
            clinical_note: Raw clinical note text.

        Returns:
            RetryResult with MedicationExtraction output.
        """
        prompt = MEDICATION_EXTRACTION_PROMPT.format(clinical_note=clinical_note)
        stricter_prompt = MEDICATION_EXTRACTION_STRICTER.format(
            clinical_note=clinical_note
        )

        logger.info(
            "medication_extraction_start",
            note_length=len(clinical_note),
        )

        result = await self.harness.execute(
            schema=MedicationExtraction,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "medication_extraction_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def summarize_clinical_note(
        self,
        clinical_note: str,
    ) -> RetryResult:
        """
        Summarize a clinical note and extract key information.

        Args:
            clinical_note: Raw clinical note text.

        Returns:
            RetryResult with ClinicalNoteSummary output.
        """
        prompt = CLINICAL_NOTE_SUMMARY_PROMPT.format(clinical_note=clinical_note)
        stricter_prompt = CLINICAL_NOTE_SUMMARY_STRICTER.format(
            clinical_note=clinical_note
        )

        logger.info(
            "clinical_summary_start",
            note_length=len(clinical_note),
        )

        result = await self.harness.execute(
            schema=ClinicalNoteSummary,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "clinical_summary_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def extract_discharge_instructions(
        self,
        clinical_note: str,
    ) -> RetryResult:
        """
        Extract discharge instructions from a clinical note.

        Args:
            clinical_note: Raw clinical note text.

        Returns:
            RetryResult with DischargeInstructions output.
        """
        prompt = DISCHARGE_INSTRUCTIONS_PROMPT.format(clinical_note=clinical_note)
        stricter_prompt = DISCHARGE_INSTRUCTIONS_STRICTER.format(
            clinical_note=clinical_note
        )

        logger.info(
            "discharge_instructions_start",
            note_length=len(clinical_note),
        )

        result = await self.harness.execute(
            schema=DischargeInstructions,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "discharge_instructions_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def interpret_lab_results(
        self,
        clinical_note: str,
    ) -> RetryResult:
        """
        Interpret laboratory test results from clinical notes.

        Args:
            clinical_note: Clinical note with lab results.

        Returns:
            RetryResult with LabResultsInterpretation output.
        """
        prompt = LAB_RESULTS_INTERPRETATION_PROMPT.format(clinical_note=clinical_note)
        stricter_prompt = LAB_RESULTS_INTERPRETATION_STRICTER.format(
            clinical_note=clinical_note
        )

        logger.info(
            "lab_results_start",
            note_length=len(clinical_note),
        )

        result = await self.harness.execute(
            schema=LabResultsInterpretation,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "lab_results_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def assess_patient_risk(
        self,
        clinical_note: str,
    ) -> RetryResult:
        """
        Assess patient risk factors and generate risk score.

        Args:
            clinical_note: Clinical note for risk assessment.

        Returns:
            RetryResult with PatientRiskAssessment output.
        """
        prompt = PATIENT_RISK_ASSESSMENT_PROMPT.format(clinical_note=clinical_note)
        stricter_prompt = PATIENT_RISK_ASSESSMENT_STRICTER.format(
            clinical_note=clinical_note
        )

        logger.info(
            "risk_assessment_start",
            note_length=len(clinical_note),
        )

        result = await self.harness.execute(
            schema=PatientRiskAssessment,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "risk_assessment_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result
