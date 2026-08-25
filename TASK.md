# TASK.md — AeroMed Local Assistant

Priority task list. See `PLANNING.md` for architecture context.

## High priority

- [ ] **Reconcile the Evaluation-layer documentation gap** — `README.md`
  and `docs/architecture.md` both still say the Evaluation layer is
  "(To be implemented)", but `src/evaluation/coordinator.py`
  (`EvaluationCoordinator`) exists and is the entry point every benchmark
  script actually uses. Update both docs to describe the real
  fan-out/coordinator pattern (see `PLANNING.md` and `ARCHITECTURE_INSIGHTS.md`)
  instead of the stale "planned" language.
- [ ] **Decide the fate of `src/benchmarks/`** — it's an empty stub package
  while `COWORK_BRIEF.md` describes it as the home for "harness, metrics
  collection, report generation." The real harness is five standalone
  root-level scripts (`benchmark_models.py`, `evaluate_system.py`,
  `export_telemetry.py`, `query_telemetry.py`, `debug_telemetry.py`).
  Either migrate them into `src/benchmarks/` as an installable package, or
  delete the stub and correct `COWORK_BRIEF.md`.
- [ ] **Populate `evals/gold/` with a real labeled dataset** — `evals/gold/`,
  `evals/synthetic/`, and `evals/results/` are all currently empty.
  Benchmark numbers today measure live-model latency/retry/validation
  behavior on ad-hoc inputs, not accuracy against ground truth. Without a
  gold set, "success rate" only measures schema-validation pass rate, not
  correctness.
- [ ] **Fix the `src/application/` path reference in
  `PROJECT_COMPLETION_SUMMARY.md`** — it cites
  `src/application/{aviation,healthcare}/*.py`, which does not exist; the
  real path is `src/verticals/{aviation,healthcare}/`. That document also
  self-declares `Status: PRODUCTION READY` with no CI, no gold eval set, and
  no verified test run backing the claim — downgrade the status language or
  substantiate it.

## Medium priority

- [ ] **No automated test run has been verified post-migration** — run
  `uv run pytest --cov=src` (Ollama not required for the schema/telemetry
  unit tests) and confirm the suite passes now that the project is under
  git and uv-managed.
- [ ] **Write `docs/comparison-study.md` and `docs/model-cards/`** — both
  are referenced in `README.md`'s project-structure diagram and in
  `COWORK_BRIEF.md` as if they exist; only `docs/architecture.md` is
  actually present.
- [ ] **Document or remove `scripts/graphify_merge.py` and
  `scripts/performance_test_suite.py`** — `scripts/README.md` documents only
  the four deployment scripts (`prepare-models.sh`, `start-deployment.sh`/
  `.bat`, `diagnostics.sh`); these two aren't mentioned there at all.
  `COWORK_BRIEF.md` also describes a numbered-script convention (`01_`,
  `02_`...) that none of the current scripts follow — reconcile one way or
  the other.
- [ ] **Clarify `create-fallback-doc.js` / `node_modules/` ownership** — this
  script and its ad-hoc-installed `docx` npm package (no `package.json`
  anywhere in the repo) generate
  `2026-05-22-realtime-multimodal-fallback-logic.docx`, which is an artifact
  of the sibling `realtime-multimodal-voice-assistant` project, not AeroMed.
  It was left in place (gitignored, not deleted) during this migration since
  removing another project's files wasn't in scope — confirm whether it
  should move to that project or be deleted here.

## Low priority / infra

- [x] Git repo initialized; local identity set (`Ash` /
  `ashrafuzzmanhossain@gmail.com`, local config only, no `--global`).
- [x] `.gitignore` extended: `node_modules/`, `graphify-out/`,
  `.graphify_incremental.json`/`.graphify_python`,
  `.claude/settings.local.json`, Office `.~lock.*#` files. (`.venv/`,
  `*.duckdb`, `.env`, `.pytest_cache/`, `.ruff_cache/` were already covered
  by the pre-existing `.gitignore`.)
- [x] Initial commit made — 74 files, ~475KB staged (sanity-checked via
  `git count-objects` before committing; nowhere near the 3.7GB working
  directory, which is almost entirely `.venv/` at 3.5GB).
- [x] License metadata conflict fixed — `pyproject.toml` declared
  `license = {text = "MIT"}` while `README.md` said "MIT" too; both now say
  Proprietary, backed by a new `LICENSE` file.
- [x] `uv sync` — verified. The pre-existing `.venv` was stale (created at
  the project's old path before it moved under `D:\AI_Engineering_Cockpit\`)
  and failed to resolve; deleted and let `uv sync` recreate it (83 packages
  resolved, 176 installed). Also fixed `.python-version`, which pinned an
  exact `3.11.0` patch not present on this machine (only 3.11.9 is
  installed) — changed to `3.11` so `uv sync` resolves without `-p`.
- [x] `uv run pytest -q` — 15 passed, 0 failed (no Ollama instance needed for
  these; they're schema/telemetry unit tests). 12 Pydantic v2 deprecation
  warnings surfaced (class-based `Config` in `src/schemas/base.py` and
  `src/config.py`; `min_items`/`max_items` in `src/schemas/aviation.py` and
  `healthcare.py` — should migrate to `ConfigDict`/`min_length`/`max_length`
  before Pydantic v3, but not urgent).
- [ ] `docker build` — **not verified this pass.** Docker Desktop's daemon
  was down in this environment (`docker version` client responds at 29.6.2,
  but the engine pipe `dockerDesktopLinuxEngine` wasn't found) — a known
  environment issue in this portfolio session, not a project defect. Retry
  `docker build -t aeromed:latest .` once Docker Desktop is running.
