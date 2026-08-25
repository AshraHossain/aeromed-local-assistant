# COWORK_BRIEF.md

**Project:** AeroMed Local Assistant
**Owner:** Ashraf Hossain
**Last updated:** 2026-05-21

This document is the standing context for any Claude agent (Cowork, Code, or Chat) working on this repository. Read it before starting any task. If a task contradicts something here, stop and ask before proceeding.

---

## Project Purpose

A privacy-first, fully offline AI assistant for regulated industries (aviation, healthcare, defense) where cloud LLM APIs are not viable. The system runs quantized small language models locally via Ollama, enforces structured output reliability through Pydantic validation with retry, and ships with a rigorous benchmarking harness comparing quantization levels across multiple base models.

Two demo verticals share the same reliability layer:
- **Aviation** — maintenance log analysis (part numbers, AD compliance, severity)
- **Healthcare** — clinical note summarization (medications, dosages, follow-ups)

This project is part of the 5Y AI Holdings portfolio and supports AeroSense AI and MediSense AI positioning for SBIR pursuits.

---

## Architecture (Four Layers)

```
┌─────────────────────────────────────────────────────────┐
│  Application Layer (aviation + healthcare verticals)    │
├─────────────────────────────────────────────────────────┤
│  Reliability Layer (Pydantic + instructor + retry)      │
├─────────────────────────────────────────────────────────┤
│  Inference Layer (FastAPI wrapper over Ollama)          │
├─────────────────────────────────────────────────────────┤
│  Evaluation Layer (benchmark harness + reports)         │
└─────────────────────────────────────────────────────────┘
```

Each layer is independently testable. Do not collapse boundaries between layers — the separation is the point.

---

## Directory Conventions

```
aeromed-local-assistant/
├── src/
│   ├── inference/        # Ollama client, FastAPI routes, model registry
│   ├── reliability/      # Retry harness, validation orchestration, telemetry
│   ├── schemas/          # Pydantic v2 schemas per task type
│   ├── verticals/        # aviation/, healthcare/ — vertical-specific prompts
│   └── benchmarks/       # Harness, metrics collection, report generation
├── evals/
│   ├── gold/             # Ground-truth labeled samples
│   ├── synthetic/        # Generated test inputs
│   └── results/          # Parquet outputs from benchmark runs
├── docs/
│   ├── comparison-study.md   # The standout deliverable
│   ├── architecture.md
│   └── model-cards/      # One per deployed model
├── scripts/              # One-off utility scripts (numbered: 01_, 02_, ...)
├── tests/                # pytest, mirrors src/ structure
├── COWORK_BRIEF.md       # This file
├── README.md
├── pyproject.toml
└── .python-version       # 3.11
```

---

## Tech Stack (Non-Negotiable Choices)

| Concern | Choice | Notes |
|---|---|---|
| Python version | 3.11 | Pinned via `.python-version` |
| Package manager | `uv` | Not pip, not poetry, not conda |
| Validation | Pydantic v2 | Never v1. Use `model_validate`, not `parse_obj` |
| Structured output | `instructor` | Wraps Ollama client |
| LLM serving | Ollama | Local only, no cloud fallback |
| API framework | FastAPI | With async routes |
| Linter / formatter | `ruff` | Replaces black, isort, flake8 |
| Type checker | `mypy` strict | All `src/` code must pass |
| Testing | `pytest` + `pytest-asyncio` | Coverage target ≥80% on `src/reliability/` |
| Telemetry storage | DuckDB | For benchmark results and run logs |
| Charting | `matplotlib` + `seaborn` | No plotly in the report deliverables |
| Eval framework | Custom harness | Do not reach for ragas/deepeval unless asked |

**If you think we should deviate from this list, stop and ask first.** These choices reflect deliberate decisions about portfolio positioning and deployment realism.

---

## Models In Scope

| Model | Quantizations to test |
|---|---|
| Llama 3.2 3B | Q4_K_M, Q5_K_M, Q6_K, Q8_0 |
| Mistral 7B | Q4_K_M, Q5_K_M, Q6_K, Q8_0 |
| Phi-3.5 Mini | Q4_K_M, Q5_K_M, Q6_K, Q8_0 |

Pull via Ollama on the M4 MacBook Air (primary benchmarking machine). The CentOS machine is secondary and CPU-only — skip it unless explicitly running a cross-platform comparison.

---

## Coding Style

- **Type hints everywhere.** No untyped function signatures in `src/`.
- **Docstrings:** Google style. Required on every public function and class.
- **Async by default** in `inference/` and `reliability/`. Sync only where it materially simplifies the code.
- **No bare `except:`.** Catch specific exceptions. `ValidationError` and `httpx.HTTPError` are the common ones here.
- **Logging:** structlog, JSON output. No `print()` in `src/`.
- **Configuration:** Pydantic Settings, env vars prefixed `AEROMED_`. Never hardcode model names or paths.
- **Imports:** absolute imports rooted at `src.`. No relative imports across packages.
- **Naming:** `snake_case` for functions and variables, `PascalCase` for classes and Pydantic models, `SCREAMING_SNAKE_CASE` for constants.

---

## Pydantic Schema Conventions

Every task-output schema lives in `src/schemas/` and inherits from a `TaskOutput` base class that adds a `confidence: float` field and a `source_span: str | None` field for the input chunk the answer came from.

Example skeleton:

```python
from pydantic import BaseModel, Field
from src.schemas.base import TaskOutput

class MaintenanceLogExtraction(TaskOutput):
    part_number: str = Field(..., pattern=r"^[A-Z0-9-]{4,20}$")
    ad_compliance_status: Literal["compliant", "non_compliant", "unknown"]
    severity_level: Literal["low", "medium", "high", "critical"]
    recommended_action: str = Field(..., min_length=10, max_length=500)
```

Validation failures are signal, not failure — they feed the retry harness.

---

## Reliability Layer Contract

The retry harness must:

1. Accept a Pydantic schema, a prompt template, and an input payload.
2. Call the inference layer with `instructor` for structured output.
3. On `ValidationError`, capture the error, inject it into a correction prompt, and retry up to 3 times by default.
4. After max retries, fall back to a stricter prompt template (defined per schema) for one final attempt.
5. Record every attempt to DuckDB: timestamp, model, quantization, schema name, attempt number, latency_ms, tokens_in, tokens_out, validation_outcome, error_message.
6. Return a `RetryResult` object containing the validated output (or `None`), the attempt history, and aggregate metrics.

**Never silently swallow validation errors.** They are the most valuable telemetry in the system.

---

## Benchmark Methodology

For each (model, quantization, task) triple, run the gold eval set and capture:

- **Latency:** p50, p95, p99 in ms
- **Peak memory:** RSS in MB, sampled at 100ms intervals during inference
- **Validation success rate:** % of outputs that pass Pydantic on first attempt
- **Retry distribution:** mean and p95 attempts to first valid output
- **Task accuracy:** field-level F1 against gold labels
- **Output stability:** variance across 3 runs with same input (temperature=0)

Results land in `evals/results/{run_id}/results.parquet` with a sidecar `run_metadata.json` capturing hardware specs, Ollama version, and timestamp.

The comparison study (`docs/comparison-study.md`) must be reproducible from these parquet files alone via `scripts/generate_report.py`.

---

## Things to Always Do

- Read this file at the start of every Cowork session.
- Run `ruff check` and `mypy src/` before considering a task done.
- Add a test for any new module under `src/reliability/` or `src/schemas/`.
- Update `docs/architecture.md` when adding a new layer abstraction.
- Commit in logical units with clear messages. Conventional commits format: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `bench:`.

## Things to Never Do

- Do not add cloud LLM fallbacks (no OpenAI, no Anthropic API, no Bedrock). The offline guarantee is the product.
- Do not commit model weights or large eval outputs. Use `.gitignore` aggressively.
- Do not introduce new top-level dependencies without justification in the PR description.
- Do not modify `src/schemas/` without updating the corresponding tests and gold eval data.
- Do not rename or restructure directories without first updating this brief.
- Do not generate synthetic clinical data that resembles real PHI patterns. Use clearly fictional names and identifiers.
- Do not push to `main` directly. All work goes through a feature branch.

---

## Handoff Patterns

When Cowork is given a multi-step task, structure work as follows:

1. **Acknowledge the task** by restating it in one sentence.
2. **List the files you'll create or modify** before touching anything.
3. **Execute** in order, smallest unit at a time.
4. **Verify** with `ruff`, `mypy`, and relevant tests.
5. **Summarize** what was done, what was skipped, and what needs human review.

If a task requires architectural decisions not covered in this brief, stop and ask.

---

## Author Context (for tone and writeup tasks)

When drafting READMEs, model cards, or the comparison study, write in a voice that reads as senior-engineer-precise: direct, technically specific, no marketing fluff. The target audience is technical reviewers at AI labs (Anthropic, OpenAI, xAI, DeepMind) and SBIR program officers at DoD/NIH/NSF. Assume the reader knows what quantization is; do not explain GGUF from first principles. Cite tradeoffs honestly — if Q4 loses accuracy on aviation logs, say so.

---

## Open Questions (update as resolved)

- [ ] Final choice between `instructor` and `outlines` for structured generation — benchmark both in week 2.
- [ ] Whether to include a third vertical (legal contracts) — defer to v2.
- [ ] Whether the FastAPI layer should expose OpenAI-compatible endpoints for drop-in client testing.
