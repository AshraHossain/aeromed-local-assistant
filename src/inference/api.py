"""
FastAPI server for AeroMed inference endpoints.

Provides REST API for both aviation and healthcare analysis tasks. All requests
are processed locally via Ollama. No cloud fallbacks.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.config import settings
from src.inference.client import OllamaClient
from src.logging_setup import get_logger, setup_logging
from src.reliability.telemetry import TelemetryStore
from src.verticals.aviation.tasks import AviationAnalyzer
from src.verticals.healthcare.tasks import HealthcareAnalyzer

logger = get_logger(__name__)

# Initialize logging
setup_logging()

# Create FastAPI app
app = FastAPI(
    title="AeroMed Local Assistant",
    description="Privacy-first offline AI for regulated industries",
    version="0.1.0",
)

# Global resources (initialized on startup)
ollama_client: OllamaClient | None = None
telemetry_store: TelemetryStore | None = None
aviation_analyzer: AviationAnalyzer | None = None
healthcare_analyzer: HealthcareAnalyzer | None = None


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize clients and services on startup."""
    global ollama_client, telemetry_store, aviation_analyzer, healthcare_analyzer

    logger.info("startup_event", message="Initializing AeroMed services")

    ollama_client = OllamaClient(
        base_url=settings.ollama_base_url,
        timeout=settings.ollama_timeout_seconds,
        model=settings.default_model,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )

    telemetry_store = TelemetryStore(db_path=settings.duckdb_path)

    # Check Ollama health
    health_ok = await ollama_client.health_check()
    if not health_ok:
        logger.warning("startup_event", message="Ollama server not responding")

    aviation_analyzer = AviationAnalyzer(
        client=ollama_client,
        telemetry=telemetry_store,
        model=settings.default_model,
    )

    healthcare_analyzer = HealthcareAnalyzer(
        client=ollama_client,
        telemetry=telemetry_store,
        model=settings.default_model,
    )

    logger.info("startup_event", message="AeroMed services initialized")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Clean up resources on shutdown."""
    global ollama_client

    logger.info("shutdown_event", message="Shutting down AeroMed services")

    if ollama_client:
        await ollama_client.close()

    logger.info("shutdown_event", message="AeroMed services shut down")


# ============================================================================
# HEALTH CHECK
# ============================================================================


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Status dictionary.
    """
    if not ollama_client:
        raise HTTPException(status_code=503, detail="Services not initialized")

    ollama_ok = await ollama_client.health_check()

    return {
        "status": "ok" if ollama_ok else "degraded",
        "ollama": "ok" if ollama_ok else "unreachable",
    }


# ============================================================================
# AVIATION ENDPOINTS
# ============================================================================


class MaintenanceLogRequest(BaseModel):
    """Request body for maintenance log extraction."""

    log_entry: str


class FleetComplianceRequest(BaseModel):
    """Request body for fleet compliance analysis."""

    fleet_data: str


class ADComplianceRequest(BaseModel):
    """Request body for AD compliance analysis."""

    ad_document: str


class IncidentReportRequest(BaseModel):
    """Request body for incident report analysis."""

    incident_report: str


@app.post("/api/aviation/extract-maintenance-log")
async def extract_maintenance_log(request: MaintenanceLogRequest) -> dict:
    """
    Extract structured information from a maintenance log entry.

    Args:
        request: Request containing log entry text.

    Returns:
        Structured output or error message.
    """
    if not aviation_analyzer:
        raise HTTPException(status_code=503, detail="Aviation analyzer not initialized")

    try:
        result = await aviation_analyzer.extract_maintenance_log(request.log_entry)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("maintenance_extraction_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/aviation/analyze-fleet-compliance")
async def analyze_fleet_compliance(request: FleetComplianceRequest) -> dict:
    """
    Analyze fleet compliance from aggregated records.

    Args:
        request: Request containing fleet data.

    Returns:
        Fleet compliance report or error message.
    """
    if not aviation_analyzer:
        raise HTTPException(status_code=503, detail="Aviation analyzer not initialized")

    try:
        result = await aviation_analyzer.analyze_fleet_compliance(request.fleet_data)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("fleet_compliance_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/aviation/analyze-ad-compliance")
async def analyze_ad_compliance(request: ADComplianceRequest) -> dict:
    """
    Analyze Airworthiness Directive (AD) compliance status.

    Args:
        request: Request containing AD compliance document.

    Returns:
        AD compliance analysis or error message.
    """
    if not aviation_analyzer:
        raise HTTPException(status_code=503, detail="Aviation analyzer not initialized")

    try:
        result = await aviation_analyzer.analyze_ad_compliance(request.ad_document)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("ad_compliance_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/aviation/analyze-incident-report")
async def analyze_incident_report(request: IncidentReportRequest) -> dict:
    """
    Extract and analyze aircraft incident report findings.

    Args:
        request: Request containing incident report text.

    Returns:
        Incident analysis or error message.
    """
    if not aviation_analyzer:
        raise HTTPException(status_code=503, detail="Aviation analyzer not initialized")

    try:
        result = await aviation_analyzer.analyze_incident_report(
            request.incident_report
        )

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("incident_analysis_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


# ============================================================================
# HEALTHCARE ENDPOINTS
# ============================================================================


class ClinicalNoteRequest(BaseModel):
    """Request body for clinical note analysis."""

    clinical_note: str


@app.post("/api/healthcare/extract-medication")
async def extract_medication(request: ClinicalNoteRequest) -> dict:
    """
    Extract medication information from a clinical note.

    Args:
        request: Request containing clinical note text.

    Returns:
        Extracted medication data or error message.
    """
    if not healthcare_analyzer:
        raise HTTPException(status_code=503, detail="Healthcare analyzer not initialized")

    try:
        result = await healthcare_analyzer.extract_medication(request.clinical_note)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("medication_extraction_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/healthcare/summarize-clinical-note")
async def summarize_clinical_note(request: ClinicalNoteRequest) -> dict:
    """
    Summarize a clinical note and extract key information.

    Args:
        request: Request containing clinical note text.

    Returns:
        Clinical note summary or error message.
    """
    if not healthcare_analyzer:
        raise HTTPException(status_code=503, detail="Healthcare analyzer not initialized")

    try:
        result = await healthcare_analyzer.summarize_clinical_note(request.clinical_note)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("clinical_summary_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/healthcare/extract-discharge-instructions")
async def extract_discharge_instructions(request: ClinicalNoteRequest) -> dict:
    """
    Extract discharge instructions from a clinical note.

    Args:
        request: Request containing clinical note text.

    Returns:
        Discharge instructions or error message.
    """
    if not healthcare_analyzer:
        raise HTTPException(status_code=503, detail="Healthcare analyzer not initialized")

    try:
        result = await healthcare_analyzer.extract_discharge_instructions(
            request.clinical_note
        )

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("discharge_instructions_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/healthcare/interpret-lab-results")
async def interpret_lab_results(request: ClinicalNoteRequest) -> dict:
    """
    Interpret laboratory test results from clinical notes.

    Args:
        request: Request containing clinical note text.

    Returns:
        Lab results interpretation or error message.
    """
    if not healthcare_analyzer:
        raise HTTPException(status_code=503, detail="Healthcare analyzer not initialized")

    try:
        result = await healthcare_analyzer.interpret_lab_results(request.clinical_note)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("lab_results_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/healthcare/assess-patient-risk")
async def assess_patient_risk(request: ClinicalNoteRequest) -> dict:
    """
    Assess patient risk factors and generate risk score.

    Args:
        request: Request containing clinical note text.

    Returns:
        Patient risk assessment or error message.
    """
    if not healthcare_analyzer:
        raise HTTPException(status_code=503, detail="Healthcare analyzer not initialized")

    try:
        result = await healthcare_analyzer.assess_patient_risk(request.clinical_note)

        if result.success and result.output:
            return {
                "success": True,
                "data": result.output.model_dump(),
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
        else:
            return {
                "success": False,
                "error": result.final_error,
                "attempts": result.attempt_count,
                "latency_ms": result.total_latency_ms,
            }
    except Exception as e:
        logger.error("risk_assessment_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e)) from e


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
    )