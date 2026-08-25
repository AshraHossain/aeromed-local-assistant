# AeroMed Local Assistant — Architecture

## Overview

AeroMed is a privacy-first, fully offline AI assistant for regulated industries (aviation, healthcare, defense) where cloud LLM APIs are not viable. The system runs quantized small language models locally via Ollama, enforces structured output reliability through Pydantic validation with retry logic, and ships with a rigorous benchmarking harness.

## Four-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Application Layer (aviation + healthcare verticals)        │
│  - AviationAnalyzer: Maintenance log analysis               │
│  - HealthcareAnalyzer: Clinical note summarization          │
├─────────────────────────────────────────────────────────────┤
│  Reliability Layer (Pydantic + instructor + retry)          │
│  - RetryHarness: Orchestrates retry logic with error inject │
│  - TelemetryStore: Records all attempts to DuckDB           │
├─────────────────────────────────────────────────────────────┤
│  Inference Layer (FastAPI wrapper over Ollama)              │
│  - OllamaClient: Async HTTP client with instructor support  │
│  - API routes: REST endpoints for both verticals            │
├─────────────────────────────────────────────────────────────┤
│  Evaluation Layer (benchmark harness + reports)             │
│  - BenchmarkRunner: Execute evals across models/quantizations
│  - ReportGenerator: Aggregate metrics and produce charts    │
└─────────────────────────────────────────────────────────────┘
```

Each layer is independently testable. Boundaries between layers are strict — no shortcuts across layers.

## Layer Details

### 1. Application Layer

The verticals expose high-level task interfaces. Each vertical implements task-specific analyzers.

#### Aviation Vertical

**Module:** `src/verticals/aviation/`

- **MaintenanceLogExtraction**: Extract part numbers, AD compliance status, severity, and recommended actions from maintenance logs
- **FleetComplianceReport**: Analyze aggregate compliance across multiple aircraft

**Prompt Templates:**
- `MAINTENANCE_LOG_EXTRACTION_PROMPT`: Standard prompt with schema guidance
- `MAINTENANCE_LOG_EXTRACTION_STRICTER`: Fallback with stricter JSON requirements

#### Healthcare Vertical

**Module:** `src/verticals/healthcare/`

- **MedicationExtraction**: Extract drug name, dosage, frequency, and route from clinical notes
- **ClinicalNoteSummary**: Summarize key findings, medications, and follow-up plans
- **DischargeInstructions**: Extract discharge guidance (activity restrictions, medication instructions, when to seek care)

**Prompt Templates:**
- Standard templates with schema guidance
- Stricter fallback templates for error recovery

### 2. Reliability Layer

Ensures structured output correctness through multi-attempt retry with error recovery.

#### RetryHarness

**Module:** `src/reliability/retry_harness.py`

**Workflow:**
1. Call inference with initial prompt
2. On ValidationError: Extract error details, inject into correction prompt, retry (max 3 times)
3. After max attempts: Try stricter prompt template once if provided
4. Record every attempt to telemetry

**Key Properties:**
- Never silently swallows validation errors — they're the most valuable signal
- Exponential backoff between HTTP error retries
- All metadata captured for post-hoc analysis

#### TelemetryStore

**Module:** `src/reliability/telemetry.py`

**Captures per attempt:**
- Timestamp
- Model name and quantization level
- Task schema name
- Attempt number
- Latency (ms)
- Token counts (estimated)
- Validation outcome (success, validation_error, http_error)
- Error message (if failed)

**Queries:**
- Get all attempts by schema
- Calculate success rate by model
- Export to Parquet for external analysis

### 3. Inference Layer

Wraps Ollama with async HTTP client and instructor support.

#### OllamaClient

**Module:** `src/inference/client.py`

**Capabilities:**
- Async HTTP interface over Ollama REST API
- Structured output via instructor patching
- Health checks
- Timeout and error handling

**Key Methods:**
```python
async def generate_structured(
    prompt: str,
    output_schema: Type[T],
    model: Optional[str] = None,
) -> T:
    """Generate structured output validated against Pydantic schema."""
```

#### FastAPI Server

**Module:** `src/inference/api.py`

**Endpoints:**
- `POST /health` — Health check (Ollama connectivity)
- `POST /api/aviation/extract-maintenance-log` — Extract from maintenance logs
- `POST /api/aviation/analyze-fleet-compliance` — Analyze fleet compliance
- `POST /api/healthcare/extract-medication` — Extract medications
- `POST /api/healthcare/summarize-clinical-note` — Summarize clinical notes
- `POST /api/healthcare/extract-discharge-instructions` — Extract discharge guidance

All endpoints return:
```json
{
  "success": bool,
  "data": {...},  // on success
  "error": str,   // on failure
  "attempts": int,
  "latency_ms": float
}
```

### 4. Evaluation Layer

*(To be implemented)*

**Planned:**
- BenchmarkRunner: Execute evals across all (model, quantization, task) triples
- Metrics: latency p50/p95/p99, memory, success rate, retry distribution, F1 per field
- ReportGenerator: Produce comparison study as markdown/PDF

## Schema Design

All output schemas inherit from `TaskOutput` base class:

```python
class TaskOutput(BaseModel):
    confidence: float  # 0.0-1.0
    source_span: Optional[str]  # Input text that informed this output
```

Example: `MaintenanceLogExtraction` adds:
- `part_number: str` (pattern-validated)
- `ad_compliance_status: Literal["compliant", "non_compliant", "unknown"]`
- `severity_level: Literal["low", "medium", "high", "critical"]`
- `recommended_action: str` (10-500 chars)

**Validation is strict**: Field lengths, patterns, enum values all enforced. Invalid outputs trigger retry.

## Configuration

All settings come from environment variables prefixed `AEROMED_`:

```env
AEROMED_OLLAMA_BASE_URL=http://localhost:11434
AEROMED_OLLAMA_TIMEOUT_SECONDS=300
AEROMED_DEFAULT_MODEL=llama2
AEROMED_TEMPERATURE=0.0
AEROMED_MAX_TOKENS=512
AEROMED_RETRY_MAX_ATTEMPTS=3
AEROMED_LOG_LEVEL=INFO
AEROMED_DUCKDB_PATH=./telemetry.duckdb
```

Configuration is managed via Pydantic Settings (`src/config.py`). No hardcoded values in source code.

## Logging

All logging is structured JSON via structlog. No `print()` calls in production code.

Example log entry:
```json
{
  "timestamp": "2024-05-21T10:23:45.123456",
  "event": "retry_success",
  "schema": "MaintenanceLogExtraction",
  "attempt": 2,
  "latency_ms": 1245.3
}
```

## Testing Strategy

**Unit Tests** (`tests/`):
- Schema validation (valid and invalid inputs)
- Telemetry storage and retrieval
- Reliability harness (mocked Ollama responses)

**Integration Tests** *(to be added)*:
- End-to-end with real Ollama instance
- FastAPI endpoint testing

**Target coverage:**
- ≥80% on `src/reliability/`
- Full coverage on `src/schemas/`

## Deployment Considerations

**Hardware:**
- Primary: M4 MacBook Air (benchmarking)
- Secondary: CentOS machine (CPU-only, optional)
- Minimum: 8GB RAM, 50GB disk (models + cache)

**Models Tested:**
- Llama 3.2 3B (Q4_K_M, Q5_K_M, Q6_K, Q8_0)
- Mistral 7B (Q4_K_M, Q5_K_M, Q6_K, Q8_0)
- Phi-3.5 Mini (Q4_K_M, Q5_K_M, Q6_K, Q8_0)

All via Ollama pull; weights stored locally, never transmitted to cloud.

## Future Directions

1. **OpenAI-compatible endpoints**: Drop-in compatibility for existing client libraries
2. **Third vertical**: Legal contracts analysis (deferred to v2)
3. **Extended evaluation**: Cross-platform benchmarking (Intel, Nvidia)
4. **Inference optimization**: KV-cache tuning, batch inference
