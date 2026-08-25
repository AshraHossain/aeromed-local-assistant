# Contributing to AeroMed Local Assistant

AeroMed follows the SuperClaude Framework project structure used across this
portfolio. Before making changes, read [`PLANNING.md`](PLANNING.md) for the
architecture (four-layer design, the Evaluation-layer doc/reality gap it
tracks, module responsibilities) and [`TASK.md`](TASK.md) for the current
priority list. [`COWORK_BRIEF.md`](COWORK_BRIEF.md) is the standing context
doc for any AI agent working on this repo — read it too, and stop and ask if
a task contradicts it.

## Development Setup

```bash
# Install dependencies (uv-managed; requires Python 3.11)
uv sync

# Install with dev tools explicitly (uv sync already includes the dev group)
uv sync --extra dev

# Copy environment template
cp .env.example .env

# Start Ollama (separate terminal) and pull a model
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
```

## Benchmarking

The benchmark harness is a set of root-level scripts, not a `src/` package
(see `PLANNING.md` for why `src/benchmarks/` is currently an empty stub):

```bash
uv run python evaluate_system.py      # Pre-flight: verify Ollama + models
uv run python benchmark_models.py     # Run benchmark across llama2/mistral/phi
uv run python export_telemetry.py     # Export DuckDB telemetry to Parquet
```

See `BENCHMARK.md` for the full guide.

## Docker

```bash
docker build -t aeromed:latest .
docker-compose up -d
```

`docker-compose.yml` starts both Ollama and the AeroMed API. See
`DEPLOYMENT.md` and `scripts/README.md` for air-gapped deployment scripts.

## Project Structure

| Path | Purpose |
|---|---|
| `src/schemas/` | Pydantic v2 output schemas (`TaskOutput` base) |
| `src/verticals/{aviation,healthcare}/` | Prompts + task analyzers per vertical |
| `src/reliability/` | `RetryHarness`, DuckDB-backed `TelemetryStore` |
| `src/inference/` | `OllamaClient`, FastAPI app (6 REST endpoints) |
| `src/evaluation/coordinator.py` | `EvaluationCoordinator` — see `PLANNING.md` |
| `src/config.py` | `Settings` (env vars, prefix `AEROMED_`) |
| `evals/{gold,synthetic,results}/` | Eval scaffolding — currently empty, see `TASK.md` |
| `plugins/` | Reserved extension point — see [`plugins/README.md`](plugins/README.md) |

See [`PLANNING.md`](PLANNING.md) for the authoritative architecture
reference — keep it (and `CLAUDE.md`) in sync with any structural change,
including the doc/reality gaps it tracks (Evaluation layer, `src/benchmarks/`
stub, empty `evals/gold/`).

## Conventions

- Python 3.11+, FastAPI, Pydantic v2, DuckDB, Ollama via `instructor`.
- Dependency management is **uv** (`pyproject.toml`) — no `requirements.txt`,
  no Poetry. Run `uv sync` after pulling changes that touch dependencies.
- Type hints everywhere (`mypy --strict`), Google-style docstrings on public
  functions/classes.
- Async by default in `inference/` and `reliability/`.
- `structlog` (JSON) for all logging — never `print()` in `src/`.
- Absolute imports rooted at `src.`; `snake_case` functions, `PascalCase`
  classes.
- Never silently swallow a `ValidationError` in the retry path — it's the
  signal the reliability layer exists to capture.
- Commit messages follow Conventional Commits, scoped to the project:
  `type(aeromed-local-assistant): description` (e.g.
  `feat(aeromed-local-assistant): add legal-contracts vertical`).

## License

Proprietary — see [LICENSE](LICENSE). Contributions are accepted under the
same terms as the rest of the repository.
