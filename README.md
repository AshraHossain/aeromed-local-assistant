# AeroMed Local Assistant

**Status:** 0.1.0 — Scaffold + Core Modules Complete

A privacy-first, fully offline AI assistant for regulated industries (aviation, healthcare, defense). Runs quantized language models locally via Ollama. Structured output reliability through Pydantic validation with multi-attempt retry. Built for environments where cloud LLM APIs are not viable.

## Framework

AeroMed follows the SuperClaude Framework project structure:

- [`PLANNING.md`](PLANNING.md) — architecture, module responsibilities, and
  the doc/reality gaps to know about before trusting a doc at face value
  (source of truth, kept in sync with `CLAUDE.md`)
- [`TASK.md`](TASK.md) — priority-ordered task list
- [`plugins/`](plugins/README.md) — reserved extension point for new
  verticals, a swappable inference backend, and eval scorers
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — development setup and contribution
  workflow

## Quick Start

### Prerequisites

- Python 3.11
- Ollama (running on localhost:11434)
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
# Clone and install
git clone <repo>
cd aeromed-local-assistant

# Install dependencies (uv reads pyproject.toml; dev tools are included
# automatically via [dependency-groups] — no extra flag needed)
uv sync

# Copy environment template
cp .env.example .env
```

### Start Ollama Server

```bash
# Requires Ollama installed locally
# See: https://ollama.ai

ollama serve
```

In another terminal, pull a model:

```bash
ollama pull llama2
```

### Run Tests

```bash
# All tests
uv run pytest

# With coverage
uv run pytest --cov=src

# Specific module
uv run pytest tests/test_schemas.py -v
```

### Verify Installation

```bash
# Check Python version
uv run python --version
# Expected: 3.11.x

# Check imports
uv run python -c "from src.inference.client import OllamaClient; print('OK')"

# Run type checking
uv run mypy src/ --strict

# Run linting
uv run ruff check src/
```

## Usage

### FastAPI Server

```bash
# Start server
uv run uvicorn src.inference.api:app --reload

# Server runs on http://localhost:8000
# API docs: http://localhost:8000/docs
```

### Example: Extract Maintenance Log

```bash
curl -X POST http://localhost:8000/api/aviation/extract-maintenance-log \
  -H "Content-Type: application/json" \
  -d '{"log_entry": "Engine A: Bearing wear detected in inspection per AD-2024-001. Recommend replacement within 50 flight hours."}'
```

**Response:**

```json
{
  "success": true,
  "data": {
    "part_number": "ENG-A-001",
    "ad_compliance_status": "non_compliant",
    "severity_level": "high",
    "recommended_action": "Replace bearing assembly per AD-2024-001 within 50 flight hours.",
    "confidence": 0.94,
    "source_span": "Engine A: Bearing wear detected in inspection per AD-2024-001"
  },
  "attempts": 1,
  "latency_ms": 1245.3
}
```

### Example: Summarize Clinical Note

```bash
curl -X POST http://localhost:8000/api/healthcare/summarize-clinical-note \
  -H "Content-Type: application/json" \
  -d '{
    "clinical_note": "Patient John_Doe, 55yo male. Chief complaint: chest pain 2 hours. Vitals: BP 150/90, HR 102. Exam: mild dyspnea, no murmurs. ECG: sinus tach, no ST changes. Troponin negative. Plan: discharge with follow-up in 48 hours for repeat troponin."
  }'
```

## Project Structure

```
aeromed-local-assistant/
├── src/
│   ├── inference/          # Ollama client, FastAPI server
│   │   ├── client.py       # Async OllamaClient with instructor
│   │   └── api.py          # FastAPI routes (6 endpoints)
│   ├── reliability/        # Retry harness + telemetry
│   │   ├── retry_harness.py  # Multi-attempt retry with error inject
│   │   └── telemetry.py      # DuckDB-backed attempt recording
│   ├── schemas/            # Pydantic models
│   │   ├── base.py           # TaskOutput base class
│   │   ├── aviation.py       # MaintenanceLogExtraction, FleetComplianceReport
│   │   └── healthcare.py     # MedicationExtraction, ClinicalNoteSummary, DischargeInstructions
│   ├── verticals/          # Task-specific implementations
│   │   ├── aviation/
│   │   │   ├── prompts.py    # Standard + stricter prompt templates
│   │   │   └── tasks.py      # AviationAnalyzer interface
│   │   └── healthcare/
│   │       ├── prompts.py    # Standard + stricter prompt templates
│   │       └── tasks.py      # HealthcareAnalyzer interface
│   ├── config.py           # Pydantic Settings (env vars)
│   └── logging_setup.py    # structlog JSON configuration
├── evals/
│   ├── gold/               # Ground-truth labeled samples
│   ├── synthetic/          # Generated test inputs
│   └── results/            # Parquet outputs from benchmark runs
├── docs/
│   ├── architecture.md     # Four-layer design
│   └── model-cards/        # One per deployed model
├── tests/
│   ├── test_schemas.py     # Schema validation tests
│   ├── test_telemetry.py   # DuckDB storage tests
│   └── ... (mirrors src/ structure)
├── scripts/                # One-off utilities (numbered 01_, 02_, ...)
├── pyproject.toml          # uv/pip configuration + tool settings
├── .python-version         # 3.11
├── .env.example            # Template environment variables
├── COWORK_BRIEF.md         # Project standing context
└── README.md               # This file
```

## Architecture

See [docs/architecture.md](docs/architecture.md) for detailed four-layer design.

**TL;DR:**

1. **Application Layer** (AviationAnalyzer, HealthcareAnalyzer)
   - High-level task interfaces

2. **Reliability Layer** (RetryHarness, TelemetryStore)
   - Validation with multi-attempt retry
   - All attempts recorded to DuckDB

3. **Inference Layer** (OllamaClient, FastAPI)
   - Async HTTP client over Ollama REST API
   - REST endpoints for both verticals

4. **Evaluation Layer** *(planned)*
   - Benchmark harness for (model, quantization, task) triples
   - Metrics: latency, memory, success rate, accuracy

## Development

### Code Style

- Type hints everywhere (`mypy --strict`)
- Google-style docstrings on all public functions/classes
- Async by default in inference/ and reliability/
- No bare `except:` — catch specific exceptions
- structlog (JSON) for all logging, never `print()`
- Pydantic Settings for config, env vars prefixed `AEROMED_`
- Absolute imports rooted at `src.`
- `snake_case` for functions, `PascalCase` for classes

### Linting & Type Checking

```bash
# Type check (strict mode)
uv run mypy src/ --strict

# Lint & format
uv run ruff check src/
uv run ruff format src/

# All pre-commit checks
uv run ruff check src/ && uv run mypy src/ --strict && uv run pytest tests/ -q
```

### Adding a New Task Schema

1. Create schema in `src/schemas/{vertical}.py`, inheriting from `TaskOutput`
2. Add validation constraints (pattern, enum, length bounds)
3. Write tests in `tests/test_schemas.py`
4. Create prompt templates in `src/verticals/{vertical}/prompts.py`
5. Add task method in `src/verticals/{vertical}/tasks.py`
6. Add FastAPI endpoint in `src/inference/api.py`
7. Run `ruff check`, `mypy src/ --strict`, `pytest`

## Configuration

All settings via environment variables (prefixed `AEROMED_`):

| Variable | Default | Purpose |
|----------|---------|---------|
| `AEROMED_OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `AEROMED_OLLAMA_TIMEOUT_SECONDS` | `300` | Request timeout |
| `AEROMED_DEFAULT_MODEL` | `llama2` | Default inference model |
| `AEROMED_TEMPERATURE` | `0.0` | Sampling temperature (deterministic) |
| `AEROMED_MAX_TOKENS` | `512` | Maximum response length |
| `AEROMED_RETRY_MAX_ATTEMPTS` | `3` | Max retry attempts |
| `AEROMED_LOG_LEVEL` | `INFO` | Log level (DEBUG, INFO, WARNING, ERROR) |
| `AEROMED_DUCKDB_PATH` | `./telemetry.duckdb` | Telemetry database path |

Copy `.env.example` to `.env` and customize.

## Telemetry

Every inference attempt is recorded to DuckDB with:
- Timestamp, model, quantization, schema, attempt #
- Latency (ms), token counts, validation outcome
- Error messages (if failed)

**Query success rates:**

```python
from src.reliability.telemetry import TelemetryStore

store = TelemetryStore(db_path="./telemetry.duckdb")
rates = store.get_success_rate_by_model()
# {
#   "llama2": 0.92,
#   "mistral": 0.88,
#   ...
# }
```

**Export to Parquet:**

```python
store.export_to_parquet("eval_results.parquet")
```

## Testing

### Unit Tests

```bash
# All tests
uv run pytest

# Specific test file
uv run pytest tests/test_schemas.py -v

# With coverage
uv run pytest --cov=src --cov-report=html

# Coverage report opens in htmlcov/index.html
```

### Test Coverage Target

- ≥80% on `src/reliability/` (critical path)
- Full coverage on `src/schemas/`

## Known Limitations & Open Questions

- [ ] Instructor vs. Outlines for structured generation — benchmark both
- [ ] Third vertical (legal contracts) — defer to v2
- [ ] OpenAI-compatible endpoints for drop-in client testing
- [ ] Evaluation harness not yet implemented (framework designed, code pending)

## Future Work

1. **Evaluation Framework** — Implement benchmark harness and comparison study
2. **Cross-Model Quantization Analysis** — Latency, memory, accuracy tradeoffs
3. **Client Libraries** — Python, Node.js, Go packages for local deployment
4. **Deployment Guides** — Docker containers, Kubernetes, air-gapped environments
5. **Extended Verticals** — Legal contracts, supply-chain documentation

## Support

For questions on the architecture or design decisions, see [COWORK_BRIEF.md](COWORK_BRIEF.md).

## License

Proprietary. See [LICENSE](LICENSE). All rights reserved.

## Author

Ashraf Hossain (ashrafuzzmanhossain@gmail.com)

---

**Last Updated:** 2026-05-21
