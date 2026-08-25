"""
Aviation maintenance analysis tasks.

High-level task interface for aviation log analysis. Wraps the retry harness
and inference layer.
"""


from src.inference.client import OllamaClient
from src.logging_setup import get_logger
from src.reliability.retry_harness import RetryHarness, RetryResult
from src.reliability.telemetry import TelemetryStore
from src.schemas.aviation import (
    ADComplianceAnalysis,
    FleetComplianceReport,
    IncidentReportAnalysis,
    MaintenanceLogExtraction,
)
from src.verticals.aviation.prompts import (
    AD_COMPLIANCE_ANALYSIS_PROMPT,
    AD_COMPLIANCE_ANALYSIS_STRICTER,
    FLEET_COMPLIANCE_PROMPT,
    FLEET_COMPLIANCE_STRICTER,
    INCIDENT_REPORT_ANALYSIS_PROMPT,
    INCIDENT_REPORT_ANALYSIS_STRICTER,
    MAINTENANCE_LOG_EXTRACTION_PROMPT,
    MAINTENANCE_LOG_EXTRACTION_STRICTER,
)

logger = get_logger(__name__)


class AviationAnalyzer:
    """
    Aviation maintenance analysis interface.

    Provides high-level methods for analyzing maintenance logs and fleet
    compliance. All analysis is performed locally via Ollama.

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
        Initialize aviation analyzer.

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

    async def extract_maintenance_log(
        self,
        log_entry: str,
    ) -> RetryResult:
        """
        Extract structured information from a maintenance log entry.

        Args:
            log_entry: Raw maintenance log text.

        Returns:
            RetryResult with MaintenanceLogExtraction output.
        """
        prompt = MAINTENANCE_LOG_EXTRACTION_PROMPT.format(log_entry=log_entry)
        stricter_prompt = MAINTENANCE_LOG_EXTRACTION_STRICTER.format(
            log_entry=log_entry
        )

        logger.info(
            "maintenance_extraction_start",
            log_length=len(log_entry),
        )

        result = await self.harness.execute(
            schema=MaintenanceLogExtraction,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "maintenance_extraction_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def analyze_fleet_compliance(
        self,
        fleet_data: str,
    ) -> RetryResult:
        """
        Analyze fleet compliance from aggregated records.

        Args:
            fleet_data: Fleet compliance data (JSON or text).

        Returns:
            RetryResult with FleetComplianceReport output.
        """
        prompt = FLEET_COMPLIANCE_PROMPT.format(fleet_data=fleet_data)
        stricter_prompt = FLEET_COMPLIANCE_STRICTER.format(fleet_data=fleet_data)

        logger.info(
            "fleet_compliance_start",
            data_length=len(fleet_data),
        )

        result = await self.harness.execute(
            schema=FleetComplianceReport,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "fleet_compliance_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def analyze_ad_compliance(
        self,
        ad_document: str,
    ) -> RetryResult:
        """
        Analyze Airworthiness Directive (AD) compliance status.

        Args:
            ad_document: AD compliance document text.

        Returns:
            RetryResult with ADComplianceAnalysis output.
        """
        prompt = AD_COMPLIANCE_ANALYSIS_PROMPT.format(ad_document=ad_document)
        stricter_prompt = AD_COMPLIANCE_ANALYSIS_STRICTER.format(
            ad_document=ad_document
        )

        logger.info(
            "ad_compliance_start",
            doc_length=len(ad_document),
        )

        result = await self.harness.execute(
            schema=ADComplianceAnalysis,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "ad_compliance_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result

    async def analyze_incident_report(
        self,
        incident_report: str,
    ) -> RetryResult:
        """
        Extract and analyze aircraft incident report findings.

        Args:
            incident_report: Incident report text.

        Returns:
            RetryResult with IncidentReportAnalysis output.
        """
        prompt = INCIDENT_REPORT_ANALYSIS_PROMPT.format(
            incident_report=incident_report
        )
        stricter_prompt = INCIDENT_REPORT_ANALYSIS_STRICTER.format(
            incident_report=incident_report
        )

        logger.info(
            "incident_analysis_start",
            report_length=len(incident_report),
        )

        result = await self.harness.execute(
            schema=IncidentReportAnalysis,
            prompt=prompt,
            stricter_prompt=stricter_prompt,
        )

        logger.info(
            "incident_analysis_complete",
            success=result.success,
            attempts=result.attempt_count,
            latency_ms=result.total_latency_ms,
        )

        return result
