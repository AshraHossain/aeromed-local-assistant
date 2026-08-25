# PLANNING.md — AeroMed Local Assistant

## What this is

AeroMed is a privacy-first, fully offline AI assistant for regulated
industries (aviation, healthcare, defense) where cloud LLM APIs are not
viable. It runs quantized small language models locally via Ollama, enforces
structured-output reliability through Pydantic validation with multi-attempt
retry, and ships with a local benchmarking harness that compares models and
quantization levels on latency, success rate, and retry behavior. Two demo
verticals (aviation maintenance-log analysis, healthcare clinical-note
summarization) share the same reliability layer. It supports AeroSense AI /
MediSense AI positioning for SBIR pursuits (part of the 5Y AI Holdings
portfolio).

## Architecture

### Four-layer design

```
Application Layer   — AviationAnalyzer, HealthcareAnalyzer (src/verticals/)
Reliability Layer    — RetryHarness, TelemetryStore (src/reliability/)
Inference Layer       — OllamaClient + FastAPI routes (src/inference/)
Evaluation Layer        — EvaluationCoordinator (src/evaluation/coordinator.py)
```

Each layer is meant to be independently testable, with strict boundaries.
Docs (`docs/architecture.md`, `README.md`) describe this as a clean top-down
stack, but the real call shape of the Evaluation layer is different — see
below.

### Evaluation layer actually fans out, it doesn't sit cleanly on top

`docs/architecture.md` and `README.md` both mark the Evaluation layer
`*(To be implemented)*`. That's stale: `src/evaluation/coordinator.py`
(`EvaluationCoordinator`) exists and is the entry point every root-level
benchmark/test script (`benchmark_models.py`, `evaluate_system.py`,
`test_api.py`) actually calls. `ARCHITECTURE_INSIGHTS.md` documents why its
call shape isn't the naive "layer calls the layer below" pattern: on
construction, `EvaluationCoordinator` pulls from all three lower layers in
parallel (`OllamaClient` for inference, `TelemetryStore` for reliability,
`AviationAnalyzer`/`HealthcareAnalyzer` for application) so a benchmark run
produces one audit-defensible decision record (`{model, success, latency_ms,
attempts}`) rather than requiring the caller to stitch results back together
across layers. This is deliberate for regulated-industry auditability, not
an oversight — but it does mean "Evaluation Layer (To be implemented)" in
both docs is wrong and should be corrected to describe the coordinator
pattern.

### Where the benchmark harness actually lives

`COWORK_BRIEF.md` describes `src/benchmarks/` as holding "Harness, metrics
collection, report generation." In reality `src/benchmarks/__init__.py` is
an empty stub — the harness is a set of standalone **root-level** scripts,
not a `src/` package:

| Script | Purpose |
|---|---|
| `benchmark_models.py` | Runs representative tasks across llama2/mistral/phi via `EvaluationCoordinator`, writes `benchmark_results.csv`/`.json` |
| `evaluate_system.py` | Pre-flight check — verifies Ollama connectivity and models are pulled before a benchmark run |
| `test_api.py` | 14 end-to-end tests against a running FastAPI server (all 6 endpoints) |
| `export_telemetry.py` | Exports a `TelemetryStore` DuckDB file to Parquet (`telemetry_export.parquet`) |
| `query_telemetry.py` | Ad-hoc CLI queries against telemetry (success rate by model, etc.) |
| `debug_telemetry.py` | Debugging helper for inspecting raw telemetry rows |

Treat `src/benchmarks/` as an unfilled placeholder, not a bug to "fix" by
guessing — if it gets filled in, these root scripts are the reference
implementation to migrate in.

### `evals/` is scaffolding, not yet populated

`evals/gold/`, `evals/synthetic/`, and `evals/results/` all exist but are
**empty** — there is no committed gold-standard dataset yet. Current
benchmarking measures live-model behavior (latency, retry count, validation
success) against ad-hoc task inputs in the benchmark scripts, not against a
fixed labeled eval set. `docs/comparison-study.md` and `docs/model-cards/`
are referenced in `README.md`'s project-structure diagram and in
`COWORK_BRIEF.md` but do not exist — only `docs/architecture.md` is present.

### Module responsibilities (source of truth: actual code, not docs)

| Module | Path | Purpose |
|---|---|---|
| Schemas | `src/schemas/` | `TaskOutput` base (`confidence`, `source_span`) plus per-task Pydantic v2 models in `aviation.py`/`healthcare.py`, strictly validated (patterns, enums, length bounds) |
| Verticals | `src/verticals/{aviation,healthcare}/` | `prompts.py` (standard + stricter fallback templates), `tasks.py` (`AviationAnalyzer`/`HealthcareAnalyzer`) |
| Reliability | `src/reliability/retry_harness.py`, `telemetry.py` | `RetryHarness`: call → on `ValidationError` inject error into a correction prompt → retry (max `AEROMED_RETRY_MAX_ATTEMPTS`, default 3) → try stricter template once → record every attempt. `TelemetryStore`: DuckDB-backed attempt log (timestamp, model, schema, attempt #, latency, validation outcome) |
| Inference | `src/inference/client.py`, `api.py` | `OllamaClient` — async HTTP over Ollama REST, `instructor`-patched structured output. FastAPI app with 6 REST endpoints (`/health` + 5 extraction/summarization routes) |
| Evaluation | `src/evaluation/coordinator.py` | `EvaluationCoordinator` — see fan-out note above |
| Config | `src/config.py` | `Settings` (pydantic-settings), env-prefixed `AEROMED_`, loaded from `.env` |
| Logging | `src/logging_setup.py` | `structlog` JSON logging; no `print()` in production code |

Note one doc/reality naming mismatch: `PROJECT_COMPLETION_SUMMARY.md` refers
to `src/application/{aviation,healthcare}/*.py` — that path does not exist.
The real path is `src/verticals/{aviation,healthcare}/`. That document also
self-declares `Status: PRODUCTION READY`, which should be treated as an
aspirational/marketing claim rather than a verified state — there is no CI
config, no committed eval dataset, and (per README's own "Known
Limitations") the evaluation harness framework is still described as
partially designed.

### JS tooling in this repo is not part of AeroMed

`node_modules/` (99MB, 22 packages, headlined by `docx`) has **no owning
`package.json`** anywhere in the repo — it backs a single ad-hoc script,
`create-fallback-doc.js`, which generates
`2026-05-22-realtime-multimodal-fallback-logic.docx`. That filename and the
script's hardcoded output path show this is leftover tooling from work on
`realtime-multimodal-voice-assistant` (a sibling, excluded project), not
AeroMed's own tooling — it ended up in this directory incidentally. It is
gitignored (`node_modules/`) and left in place rather than deleted, since
removing another project's generated artifact wasn't in scope for this
migration; see `TASK.md`.

### Configuration

All settings come from environment variables prefixed `AEROMED_`, loaded via
`pydantic-settings` from `.env` (see `.env.example` for the full template —
no real `.env` exists in this repo, so there was nothing to gitignore for
secrets beyond the existing `.env` rule). Key vars: `AEROMED_OLLAMA_BASE_URL`,
`AEROMED_DEFAULT_MODEL`, `AEROMED_RETRY_MAX_ATTEMPTS`, `AEROMED_DUCKDB_PATH`.

### Deployment

`Dockerfile` (single-stage, `python:3.11-slim`, `pip install -e .`) +
`docker-compose.yml` (Ollama + AeroMed API, two services, health-checked).
`scripts/` holds four deployment helpers documented in `scripts/README.md`
(`prepare-models.sh`, `start-deployment.sh`/`.bat`, `diagnostics.sh`) —
`COWORK_BRIEF.md` describes a numbered-script convention (`01_`, `02_`...)
that these scripts don't follow, and two more scripts
(`scripts/graphify_merge.py`, `scripts/performance_test_suite.py`) exist but
aren't documented in `scripts/README.md` at all.

### Data files (regenerable — gitignored)

`telemetry*.duckdb` (main + one per model/domain benchmark combination),
`.telemetry/`, `.venv/`, `node_modules/`, `graphify-out/`,
`.graphify_incremental.json`/`.graphify_python` are all gitignored as
regenerable local state. `benchmark_results.csv`/`.json` and
`telemetry_export.parquet` are small (single-digit KB) example outputs and
were left tracked — they aren't the multi-GB data the exclusion rules are
aimed at.

## Key design constraints

- **Fully offline** — no cloud LLM calls; everything routes through a local
  Ollama instance. Air-gapped deployment is a first-class use case
  (`Dockerfile`, `DEPLOYMENT.md`).
- **Structured output is strict** — every task schema inherits `TaskOutput`;
  field patterns/enums/length bounds are enforced, invalid output triggers
  retry rather than being silently accepted.
- **Never swallow validation errors** — `RetryHarness` treats them as the
  most valuable signal; every attempt (success or failure) is recorded to
  DuckDB telemetry, never discarded.
- **`structlog` only, JSON** — no `print()` in `src/`.
- **Type hints + `mypy --strict`**, Google-style docstrings, absolute
  imports rooted at `src.`.
- **Async by default** in `inference/` and `reliability/`.

## Next steps (not yet done)

See `TASK.md` for the prioritized list. Highlights: reconcile the
Evaluation-layer "to be implemented" docs against the working
`EvaluationCoordinator`, decide whether `src/benchmarks/` should absorb the
root-level scripts or be removed as a stub, and populate `evals/gold/` with
an actual labeled dataset before treating any benchmark number as more than
a smoke test.
