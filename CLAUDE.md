# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AeroMed is a privacy-first, fully offline AI assistant for regulated
industries (aviation, healthcare, defense). It runs quantized small language
models locally via Ollama, enforces structured-output reliability through
Pydantic validation with multi-attempt retry, and ships with a local
benchmarking harness. Two demo verticals — aviation maintenance-log analysis
and healthcare clinical-note summarization — share the same reliability
layer.

## Commands

```bash
# Install dependencies (uv-managed, Python 3.11)
uv sync

# Copy environment template
cp .env.example .env

# Start Ollama (separate terminal), pull a model
ollama serve
ollama pull llama2

# Run the FastAPI server
uv run uvicorn src.inference.api:app --reload
# → http://localhost:8000, docs at /docs

# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/test_schemas.py -v

# With coverage
uv run pytest --cov=src --cov-report=html

# Code quality (all required before committing)
uv run ruff check src/
uv run ruff format src/
uv run mypy src/ --strict

# Benchmark harness (root-level scripts, not a src/ package — see below)
uv run python evaluate_system.py      # pre-flight: Ollama + models present
uv run python benchmark_models.py     # benchmark across llama2/mistral/phi

# Docker
docker build -t aeromed:latest .
docker-compose up -d
```

## Architecture

### Four-layer design

```
Application Layer   — AviationAnalyzer, HealthcareAnalyzer (src/verticals/)
Reliability Layer    — RetryHarness, TelemetryStore (src/reliability/)
Inference Layer       — OllamaClient + FastAPI (src/inference/)
Evaluation Layer        — EvaluationCoordinator (src/evaluation/coordinator.py)
```

### The Evaluation layer fans out, it doesn't sit cleanly on top

`docs/architecture.md` and `README.md` both still mark the Evaluation layer
`(To be implemented)` — that's stale. `EvaluationCoordinator` exists and is
the entry point every benchmark/test script actually calls. On construction
it pulls from all three lower layers in parallel (inference client,
telemetry store, both vertical analyzers) so a single benchmark run produces
one audit-defensible decision record. See `PLANNING.md` and
`ARCHITECTURE_INSIGHTS.md` for the full reasoning — this is a documented
design decision for regulated-industry auditability, not a bug, but the
"to be implemented" docs need correcting to match it.

### Module responsibilities

| Module | Path | Purpose |
|---|---|---|
| Schemas | `src/schemas/` | `TaskOutput` base (`confidence`, `source_span`) + per-task Pydantic v2 models, strictly validated |
| Verticals | `src/verticals/{aviation,healthcare}/` | `prompts.py` (standard + stricter fallback), `tasks.py` (`*Analyzer`) |
| Reliability | `src/reliability/retry_harness.py`, `telemetry.py` | `RetryHarness` (validate → inject error → retry, max `AEROMED_RETRY_MAX_ATTEMPTS`) + DuckDB `TelemetryStore` |
| Inference | `src/inference/client.py`, `api.py` | `OllamaClient` (async, `instructor`-patched) + FastAPI (6 REST endpoints) |
| Evaluation | `src/evaluation/coordinator.py` | `EvaluationCoordinator` — see fan-out note above |
| Config | `src/config.py` | `Settings` (pydantic-settings, env prefix `AEROMED_`, loads `.env`) |

`src/benchmarks/` is an **empty stub** package — the actual benchmark
harness is five standalone root-level scripts (`benchmark_models.py`,
`evaluate_system.py`, `export_telemetry.py`, `query_telemetry.py`,
`debug_telemetry.py`). `evals/gold/`, `evals/synthetic/`, `evals/results/`
are all currently **empty** — there is no committed gold-standard eval
dataset yet. See `PLANNING.md` and `TASK.md` for the full list of
doc/reality gaps (including a stale `src/application/` path reference in
`PROJECT_COMPLETION_SUMMARY.md` — the real path is `src/verticals/`).

## Key Conventions

**Fully offline**: no cloud LLM calls — everything routes through a local
Ollama instance. Air-gapped deployment is first-class (`Dockerfile`,
`DEPLOYMENT.md`).

**Structured output is strict**: every task schema inherits `TaskOutput`;
field patterns/enums/length bounds are enforced. Invalid output triggers
retry, never a silent pass.

**Never swallow validation errors**: `RetryHarness` treats them as the most
valuable signal; every attempt (success or failure) is recorded to DuckDB
telemetry.

**Type hints + `mypy --strict`**, Google-style docstrings, absolute imports
rooted at `src.`, `snake_case` functions / `PascalCase` classes.

**Async by default** in `inference/` and `reliability/`.

**`structlog` only, JSON** — no `print()` in `src/`.

## Framework conventions

This project follows the SuperClaude Framework structure adopted across the
portfolio:

- **`PLANNING.md`** is the source-of-truth architecture doc — keep it in
  sync with the Architecture section above when either changes. It also
  tracks the Evaluation-layer and `src/benchmarks/` documentation/reality
  gaps described there.
- **`TASK.md`** holds the priority-ordered task list; check it before
  picking up new work.
- **`plugins/`** is the reserved extension point for new verticals, a
  swappable inference backend, and eval scorers for the (currently empty)
  `evals/gold/` dataset — see `plugins/README.md`.
- **`CONTRIBUTING.md`** documents the development setup (`uv sync`,
  `uv run uvicorn src.inference.api:app --reload`) for contributors.
- Dependency management is **uv** — `pyproject.toml` at the repo root. No
  `requirements.txt`, no Poetry.
- `node_modules/` and `create-fallback-doc.js` in this directory belong to a
  sibling project (`realtime-multimodal-voice-assistant`), not AeroMed —
  see `PLANNING.md` for why they're gitignored rather than deleted.
