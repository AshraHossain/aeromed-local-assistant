# AeroMed Model Benchmarking Guide

## Quick Start

### Prerequisites
1. **Ollama running** (in another terminal):
   ```bash
   ollama serve
   ```

2. **Models available**:
   - Llama2: `ollama pull llama2`
   - Mistral: `ollama pull mistral`
   - Phi: `ollama pull phi`

### Run Full Benchmark

**Option 1: Quick Benchmark (5-10 minutes)**
```bash
python evaluate_system.py      # Verify setup and models
python benchmark_models.py     # Run quick benchmark (4 tasks × 3 models)
```

**Option 2: Full Test Suite (30-45 minutes)**
```bash
# Terminal 1: Start API server
python -m uvicorn src.inference.api:app --reload

# Terminal 2: Run full test suite
python test_api.py
```

### View & Analyze Results

```bash
# Export telemetry to Parquet
python export_telemetry.py

# View benchmark CSV results
cat benchmark_results.csv

# Analyze in Python
python -c "
import pandas as pd
df = pd.read_parquet('telemetry_export.parquet')
print(df.groupby('model')['latency_ms'].describe())
"
```

## What Gets Measured

### Per-Run Metrics
- **Model**: llama2, mistral, or phi
- **Latency (ms)**: End-to-end inference time
- **Success**: Did validation pass?
- **Attempts**: How many retries needed?
- **Wall-Clock Time**: Total elapsed seconds
- **Tokens**: Input and output token counts

### Aggregated Metrics
- **Success Rate %**: Validation pass rate per model
- **Mean/Median/Min/Max Latency**: Distribution analysis
- **Per-Task Performance**: How each model handles different task types

## Expected Results

### Typical Latency Range
- **Llama2 (7B, Q4_K_M)**: 20-50 seconds per inference
- **Mistral (7B, Q4_K_M)**: 15-40 seconds per inference
- **Phi (3.8B, Q4_K_M)**: 10-30 seconds per inference

(These are local machine estimates; actual times depend on CPU/hardware)

### Success Rate Expectations
- All models should achieve **90%+ success rate** on well-formed inputs
- Retry logic should handle most transient failures
- Fallback to stricter prompts improves reliability

## Interpreting Results

### Choosing Your Model

**For Production:**
```
Fast + Reliable = ★★★ RECOMMENDED
  Use: Phi (fastest, sufficient accuracy)
  OR: Mistral (balanced performance)

Most Reliable = ★★ RECOMMENDED
  Use: Phi (small but capable)
  OR: Llama2 (battle-tested open model)

Most Accurate = ★ CONSIDER IF
  Use: Llama2 (largest context window)
```

### Red Flags
- Success rate < 80% → Increase retries or improve prompts
- Latency > 60 seconds → Check Ollama loaded model in memory
- Token counts > 300 output → Reduce max_tokens in config.py

## Files Generated

After benchmarking:
- `benchmark_results.csv` — Structured results for spreadsheet analysis
- `benchmark_results.json` — Raw results for programmatic access
- `telemetry_export.parquet` — Full telemetry for statistical analysis
- `telemetry_<model>_<test>.duckdb` — Per-test telemetry databases

## Next Steps After Benchmarking

1. **Document Results**
   ```bash
   # Add findings to Notes.md
   # Include: Best model, latency, success rates, recommendations
   ```

2. **Create Dockerfile**
   ```dockerfile
   # Base on official Python image
   # Add Ollama as service
   # Copy AeroMed code
   # Use recommended model
   ```

3. **Test in Container**
   ```bash
   docker build -t aeromed:latest .
   docker run --rm -p 8000:8000 -p 11434:11434 aeromed:latest
   python test_api.py  # Run tests against container
   ```

## Troubleshooting

### Models Not Available
```bash
# Check what's installed
ollama list

# Pull missing models
ollama pull llama2
ollama pull mistral
ollama pull phi
```

### Timeout Errors
- Increase `timeout=120.0` in benchmark scripts
- Ensure Ollama has enough RAM (16GB+ recommended)
- Check no other heavy processes running

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt
# or
uv sync
```

### API Not Responding
```bash
# Make sure server is running in another terminal
python -m uvicorn src.inference.api:app --reload

# Check port 8000 is available
netstat -tuln | grep 8000
```

## Performance Tuning

### Improve Latency
1. Use smaller model (Phi) instead of Llama2
2. Reduce max_tokens in config.py
3. Increase temperature tolerance (allows more variation)
4. Pre-load model in Ollama memory

### Improve Accuracy
1. Use larger model (Llama2) instead of Phi
2. Use stricter validation schemas
3. Improve prompt templates with examples
4. Increase retry attempts

## Questions?

See [Notes.md](Notes.md) for architecture overview and [README.md](README.md) for general usage.

---

**Last Updated**: 2026-05-21  
**Version**: 0.1.0
