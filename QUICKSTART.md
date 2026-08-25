# AeroMed Quick Start Guide

Fast-track deployment guide for common scenarios.

## 60-Second Setup (Development)

```bash
# 1. Pull models (requires internet)
ollama pull llama2 mistral phi

# 2. Start containers
docker-compose up -d

# 3. Wait for healthy status
docker-compose ps

# 4. Test API
curl http://localhost:8000/health
```

## Scenario 1: Local Development

**Goal:** Run AeroMed locally for testing and debugging.

```bash
# Start services
./scripts/start-deployment.sh

# View logs as they happen
docker-compose logs -f

# Test the API
curl http://localhost:8000/health

# Run benchmarks
docker exec -it aeromed-api python benchmark_models.py

# Stop when done
docker-compose down
```

---

## Scenario 2: Air-Gapped Production (Recommended for Regulated Environments)

**Goal:** Deploy to isolated environment with no internet access.

### On Internet-Connected Machine

```bash
# Pull models locally
./scripts/prepare-models.sh

# Verify models cached
ollama list
```

Models are now cached in `~/.ollama/models`

### On Air-Gapped Machine

```bash
# Copy entire aeromed/ directory (includes cached models)
# OR mount the .ollama directory from the internet-connected machine

# Start deployment
./scripts/start-deployment.sh

# Verify health
curl http://localhost:8000/health
```

---

## Scenario 3: Production with Custom Configuration

**Goal:** Deploy with production settings and monitoring.

```bash
# Create production environment file
cat > .env << EOF
AEROMED_LOG_LEVEL=info
AEROMED_TEMPERATURE=0.0
AEROMED_MAX_TOKENS=500
OLLAMA_BASE_URL=http://ollama:11434
EOF

# Start with custom config
./scripts/start-deployment.sh --env-file .env

# Monitor logs
docker-compose logs --follow

# Collect diagnostics (if issues arise)
./scripts/diagnostics.sh /var/log/aeromed
```

---

## Scenario 4: CI/CD Pipeline Deployment

**Goal:** Automated deployment in continuous integration.

```bash
#!/bin/bash
set -e

# Pre-pull models
./scripts/prepare-models.sh

# Build Docker image (if custom changes)
# docker build -t aeromed:custom .

# Start deployment
./scripts/start-deployment.sh

# Run integration tests
docker exec aeromed-api python -m pytest tests/

# If tests fail, capture diagnostics
if [ $? -ne 0 ]; then
    ./scripts/diagnostics.sh /tmp/ci-diagnostics
    exit 1
fi

echo "✓ Deployment successful"
```

---

## API Testing Cheat Sheet

### Health Check
```bash
curl http://localhost:8000/health
```

### Aviation: Maintenance Analysis
```bash
curl -X POST http://localhost:8000/analyze/aviation/maintenance \
  -H "Content-Type: application/json" \
  -d '{
    "maintenance_log": "Engine A: Bearing wear detected. Recommend replacement within 50 flight hours."
  }'
```

### Aviation: AD Compliance
```bash
curl -X POST http://localhost:8000/analyze/aviation/ad_compliance \
  -H "Content-Type: application/json" \
  -d '{
    "airworthiness_directive": "AIRWORTHINESS DIRECTIVE AD-2024-012. Inspect landing gear within 50 flight hours."
  }'
```

### Healthcare: Medication Extraction
```bash
curl -X POST http://localhost:8000/analyze/healthcare/medication \
  -H "Content-Type: application/json" \
  -d '{
    "patient_note": "Patient: John_Doe. Assessment: Essential hypertension. Plan: Start Lisinopril 10mg once daily."
  }'
```

### Healthcare: Lab Results
```bash
curl -X POST http://localhost:8000/analyze/healthcare/lab_results \
  -H "Content-Type: application/json" \
  -d '{
    "lab_data": "Hemoglobin A1c: 7.8% (HIGH). Fasting glucose: 165 mg/dL (HIGH)."
  }'
```

---

## Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| "docker-compose: command not found" | Install Docker Desktop or `pip install docker-compose` |
| "Ollama service unhealthy" | Run `docker-compose logs ollama` to see errors |
| "API returns 503" | Wait 10 seconds for startup, check `docker-compose ps` |
| "Connection refused on port 8000" | Verify container is running: `docker ps` |
| "Out of disk space" | Models take ~12GB; check `df -h` |
| "Models not loading" | Run `ollama list` inside container to verify |

For more details:
```bash
# Collect full diagnostics
./scripts/diagnostics.sh

# View summary
cat aeromed-diagnostics-*/SUMMARY.txt
```

---

## Performance Tuning

### For Fastest Response (Low Latency)
```env
AEROMED_MAX_TOKENS=250
AEROMED_TEMPERATURE=0.0
```

### For Most Detailed Response (High Throughput)
```env
AEROMED_MAX_TOKENS=1000
AEROMED_TEMPERATURE=0.3
```

### For Most Reliable (Regulated Environments)
```env
AEROMED_MAX_TOKENS=500
AEROMED_TEMPERATURE=0.0
```

---

## Data & Logs

### View Recent Telemetry
```bash
docker exec aeromed-api head /app/.telemetry/benchmark_results.csv
```

### Export Telemetry
```bash
docker cp aeromed-api:/app/.telemetry ./aeromed-backup
```

### View API Logs
```bash
docker-compose logs aeromed-api | grep -i error
```

---

## Common Commands

```bash
# Start/stop
docker-compose up -d          # Start
docker-compose down           # Stop
docker-compose restart        # Restart

# Logs
docker-compose logs           # All logs
docker-compose logs -f        # Stream logs
docker-compose logs aeromed   # API logs only

# Status
docker-compose ps             # Service status
docker exec aeromed-api curl http://localhost:8000/health

# Models
docker exec aeromed-ollama ollama list

# Run tests
docker exec aeromed-api python benchmark_models.py
docker exec aeromed-api python -m pytest

# Shell access
docker exec -it aeromed-api bash
docker exec -it aeromed-ollama bash

# Cleanup
docker-compose down           # Stop containers
docker volume prune           # Remove unused volumes (caution!)
```

---

## Environment Variables Reference

| Variable | Default | Use Case |
|----------|---------|----------|
| `AEROMED_LOG_LEVEL` | `info` | Set to `debug` for troubleshooting |
| `AEROMED_TEMPERATURE` | `0.0` | Change to `0.3` for more varied responses |
| `AEROMED_MAX_TOKENS` | `500` | Increase for longer responses, decrease for speed |
| `OLLAMA_BASE_URL` | `http://ollama:11434` | Leave as-is unless using external Ollama |

---

## Security Checklist

For regulated environments:

- [ ] Using `AEROMED_TEMPERATURE=0.0` for reproducibility
- [ ] Logs enabled and monitored
- [ ] Network isolated (docker-compose creates isolated network)
- [ ] Data volumes encrypted (Linux: `dm-crypt`, macOS: `FileVault`)
- [ ] Access to port 8000 restricted
- [ ] Models verified (run benchmarks to test)
- [ ] Telemetry accessible for audit (`docker cp` or volume mount)

---

## Next Steps

- **For details:** Read [DEPLOYMENT.md](./DEPLOYMENT.md)
- **For script help:** Read [scripts/README.md](./scripts/README.md)
- **For architecture:** Read [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)
- **For testing:** Run `docker exec aeromed-api python benchmark_models.py`
- **For issues:** Run `./scripts/diagnostics.sh` and share the output

---

## Support Contacts

- **Architecture questions:** See [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)
- **Deployment issues:** Run `./scripts/diagnostics.sh` for diagnostics
- **API issues:** Check [test_api.py](./tests/test_api.py) for working examples
- **Troubleshooting:** See [DEPLOYMENT.md](./DEPLOYMENT.md#troubleshooting)
