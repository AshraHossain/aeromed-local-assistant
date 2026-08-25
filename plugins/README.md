# AeroMed Plugins

SuperClaude Framework `/plugins` convention. This directory is a reserved
extension point — it currently holds documentation only; there is no dynamic
plugin loader in the codebase. The three extension points below are the
natural seams in the current architecture (see `PLANNING.md` for the
four-layer design they plug into).

## 1. New verticals (Application layer)

`src/verticals/aviation/` and `src/verticals/healthcare/` are the reference
shape: a `prompts.py` (standard + stricter fallback templates) and a
`tasks.py` (an `Analyzer` class exposing task methods that call
`OllamaClient.generate_structured()` against a `TaskOutput`-derived schema
in `src/schemas/`). `README.md`'s "Future Work" already names a third
vertical (legal contracts analysis) as deferred to v2 — that's the shape a
new plugin here would take:

1. Add `src/schemas/<vertical>.py` — Pydantic models inheriting `TaskOutput`
   (`confidence`, `source_span`), with pattern/enum/length validation.
2. Add `src/verticals/<vertical>/prompts.py` and `tasks.py`.
3. Add a FastAPI route in `src/inference/api.py`.
4. Add tests under `tests/verticals/<vertical>/` and `tests/schemas/`.

## 2. Inference backend (Inference layer)

`src/inference/client.py` (`OllamaClient`) is the only backend implemented —
async HTTP over the Ollama REST API, `instructor`-patched for structured
output. Swapping in a different local-inference backend (llama.cpp server,
vLLM, LM Studio) means implementing the same
`generate_structured(prompt, output_schema, model) -> T` contract so
`RetryHarness` and `EvaluationCoordinator` don't need to change. No
backend-selection abstraction exists yet — `OllamaClient` is imported
directly, so this would also need a small factory/interface extraction
first.

## 3. Eval scorers (Evaluation layer)

`evals/gold/`, `evals/synthetic/`, and `evals/results/` are scaffolded but
currently **empty** (see `PLANNING.md` and `TASK.md`) — there is no gold
dataset or scorer wired up yet. Today "success" only means schema
validation passed, not that the extraction was factually correct. A real
eval plugin here would:

1. Populate `evals/gold/` with labeled (input, expected-output) pairs per
   task schema.
2. Add a scorer that diffs `EvaluationCoordinator` output against the gold
   label (field-level F1, not just validation pass/fail).
3. Write results to `evals/results/` (already gitignored except
   `.gitkeep`, per the existing `.gitignore`) and feed
   `docs/comparison-study.md` (referenced in `README.md` but not yet
   written).

This is the highest-value plugin to build next — see `TASK.md`.
