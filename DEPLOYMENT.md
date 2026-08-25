# AeroMed Docker Deployment Guide

## Overview

AeroMed is packaged as a containerized application designed for **air-gapped, offline deployment** in regulated environments (aviation, healthcare, defense). This guide covers deployment scenarios from development to production.

## Prerequisites

- Docker and Docker Compose installed
- Ollama installed locally (for model pre-pulling)
- For production: 4GB RAM minimum, 10GB disk for models
- For air-gapped: Network isolation capability

## Quick Start (Development)

```bash
# 1. Pre-pull models on your host machine
ollama pull llama2
ollama pull mistral
ollama pull phi

# 2. Start the stack
docker-compose up -d

# 3. Verify services are healthy
docker-compose ps
# Should show: aeromed-ollama (healthy), aeromed-api (healthy)

# 4. Test the API
curl http://localhost:8000/health

# 5. Run benchmarks to verify models
docker exec -it aeromed-api python benchmark_models.py
```

## Production Deployment (Air-Gapped)

### Step 1: Prepare the Host Machine

```bash
# Pull models on a machine with internet access
ollama pull llama2
ollama pull mistral
ollama pull phi

# Verify models are cached
ollama list
# Shows: llama2:latest, mistral:latest, phi:latest
```

### Step 2: Build the Docker Image

```bash
# From the project root
docker build -t aeromed:latest .

# Verify the image
docker images | grep aeromed
```

### Step 3: Deploy to Air-Gapped Environment

**Option A: Using Docker Compose (Recommended)**

```bash
# Copy to target environment:
# - docker-compose.yml
# - .env file (optional, for environment overrides)

# On the air-gapped machine:
docker-compose up -d

# The compose file automatically:
# - Mounts pre-pulled Ollama models from the host
# - Creates persistent volumes for data and telemetry
# - Configures network isolation between services
# - Sets up health checks
```

**Option B: Using Docker Run Directly**

```bash
# Run Ollama container with pre-pulled models
docker run -d \
  --name aeromed-ollama \
  --net aeromed-network \
  -p 11434:11434 \
  -v /path/to/ollama/models:/root/.ollama \
  ollama/ollama:latest

# Run AeroMed API container
docker run -d \
  --name aeromed-api \
  --net aeromed-network \
  -p 8000:8000 \
  -v aeromed-data:/app/data \
  -v aeromed-telemetry:/app/.telemetry \
  -e OLLAMA_BASE_URL=http://aeromed-ollama:11434 \
  -e AEROMED_LOG_LEVEL=info \
  aeromed:latest

# Create the network first if not using compose
docker network create aeromed-network
```

## Environment Configuration

### Available Environment Variables

| Variable | Default | Purpose | Adjustable |
|----------|---------|---------|-----------|
| `AEROMED_LOG_LEVEL` | `info` | Logging verbosity (debug, info, warning, error) | Yes |
| `AEROMED_TEMPERATURE` | `0.0` | LLM temperature (0.0 = deterministic, 1.0 = creative) | Yes |
| `AEROMED_MAX_TOKENS` | `500` | Max tokens per LLM response | Yes |
| `OLLAMA_BASE_URL` | `http://ollama:11434` | Ollama service endpoint | Yes |
| `AEROMED_DUCKDB_PATH` | `/app/data/telemetry.duckdb` | Telemetry database location | No |

### Override with .env File

Create `.env` file in same directory as docker-compose.yml:

```env
AEROMED_LOG_LEVEL=debug
AEROMED_TEMPERATURE=0.3
AEROMED_MAX_TOKENS=1000
```

Then start services:

```bash
docker-compose --env-file .env up -d
```

## Monitoring and Troubleshooting

### Check Service Health

```bash
# View all containers
docker-compose ps

# View logs
docker-compose logs aeromed-api          # API logs
docker-compose logs ollama                # Ollama logs
docker-compose logs --follow aeromed-api  # Stream logs

# Check health endpoint
curl http://localhost:8000/health
# Response: {"status": "healthy"}
```

### Common Issues

**Issue: Ollama container unhealthy**

```bash
# Check if Ollama is responding
docker exec aeromed-ollama curl -f http://localhost:11434/api/tags

# View logs
docker-compose logs ollama
```

**Issue: AeroMed can't reach Ollama**

```bash
# Verify network connectivity
docker exec aeromed-api curl http://aeromed-ollama:11434/api/tags

# Check service name in docker-compose.yml - should be "ollama" in service name
```

**Issue: Models not loading**

```bash
# List models in container
docker exec aeromed-ollama ollama list

# Pull models if missing (requires internet or mounted cache)
docker exec aeromed-ollama ollama pull mistral
```

**Issue: Disk space errors**

```bash
# Check available space
docker exec aeromed-ollama df -h /root/.ollama

# Models are typically:
# - llama2: ~4GB
# - mistral: ~5GB
# - phi: ~2.5GB
```

## Data Persistence

### Volumes

Three volumes are created by docker-compose:

```yaml
ollama-models:       # ~/root/.ollama (LLM model cache)
aeromed-data:        # /app/data (API data, databases)
aeromed-telemetry:   # /app/.telemetry (metrics, benchmarks)
```

### Backup Telemetry Data

```bash
# Export telemetry data
docker cp aeromed-api:/app/.telemetry ./aeromed-telemetry-backup

# List telemetry files
docker exec aeromed-api ls -la /app/.telemetry

# View recent benchmarks
docker exec aeromed-api cat /app/.telemetry/benchmark_results.csv
```

### Reset Containers (Development Only)

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (deletes all data)
docker volume rm aeromed-data aeromed-telemetry

# Restart fresh
docker-compose up -d
```

## API Testing

### Health Check

```bash
curl http://localhost:8000/health
```

### Aviation Analysis

```bash
curl -X POST http://localhost:8000/analyze/aviation/maintenance \
  -H "Content-Type: application/json" \
  -d '{
    "maintenance_log": "Engine A: Bearing wear detected. Recommend replacement within 50 flight hours."
  }'
```

### Healthcare Analysis

```bash
curl -X POST http://localhost:8000/analyze/healthcare/medication \
  -H "Content-Type: application/json" \
  -d '{
    "patient_note": "Patient: John_Doe, 55 years old. Chief complaint: Hypertension. Plan: Start Lisinopril 10mg once daily."
  }'
```

## Security Considerations for Regulated Environments

1. **Network Isolation**: Services communicate over isolated docker network, not host network
2. **No Cloud Fallbacks**: All processing is offline; no external API calls
3. **Persistent Logging**: All inferences logged to DuckDB for audit trails
4. **Model Pinning**: Use specific model versions in ollama-compose.yml, not `latest` tag
5. **Volume Encryption**: For production, mount volumes on encrypted filesystems
6. **Access Control**: Restrict API access with firewall rules on host port 8000

## Performance Tuning

### For High Throughput

```bash
# Increase token limit for longer responses
AEROMED_MAX_TOKENS=1000

# Use faster model (mistral) instead of larger (llama2)
# Adjust in benchmark_models.py MODELS list
```

### For Low Latency

```bash
# Reduce token limit
AEROMED_MAX_TOKENS=250

# Use phi (smallest, fastest) model
AEROMED_TEMPERATURE=0.0  # Deterministic = faster
```

### For GPU Acceleration

If host has GPU:

```bash
# In docker-compose.yml, add to ollama service:
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

## Deployment Checklist

### Pre-Deployment

- [ ] Models pre-pulled on host machine
- [ ] Docker image built and tested locally
- [ ] docker-compose.yml copied to target environment
- [ ] .env file created with production settings
- [ ] Network isolation verified (if air-gapped)
- [ ] Disk space verified (15GB minimum for all models)

### Post-Deployment

- [ ] Services healthy: `docker-compose ps`
- [ ] Health endpoint responds: `curl http://localhost:8000/health`
- [ ] Telemetry directory writable: `docker exec aeromed-api ls -la /app/.telemetry`
- [ ] Models available: `docker exec aeromed-ollama ollama list`
- [ ] Benchmark run succeeds: `docker exec aeromed-api python benchmark_models.py`
- [ ] Test with sample aviation data
- [ ] Test with sample healthcare data

### Compliance & Auditing

- [ ] Telemetry enabled and collecting data
- [ ] Audit logs accessible in `/app/.telemetry/`
- [ ] DuckDB database initialized at `/app/data/telemetry.duckdb`
- [ ] All decisions documented and timestamped

## Rollback Procedures

```bash
# Stop current deployment
docker-compose down

# Restore from backup
docker volume rm aeromed-data
docker cp ./aeromed-data-backup aeromed-data

# Restart with previous image version
docker-compose up -d
```

## Support and Diagnostics

### Capture Diagnostic Bundle

```bash
# Create diagnostics directory
mkdir aeromed-diagnostics

# Capture logs, configs, and health status
docker-compose logs > aeromed-diagnostics/logs.txt
docker-compose ps > aeromed-diagnostics/services.txt
docker exec aeromed-api python -m pip freeze > aeromed-diagnostics/dependencies.txt

# Capture telemetry summary
docker exec aeromed-api head -20 /app/.telemetry/benchmark_results.csv > aeromed-diagnostics/benchmark-summary.txt

# Compress for sharing
tar -czf aeromed-diagnostics.tar.gz aeromed-diagnostics/
```

## References

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Ollama Container Guide](https://github.com/ollama/ollama/blob/main/docs/docker.md)
- [Air-Gapped Deployment Patterns](../../ARCHITECTURE_INSIGHTS.md)
- [AeroMed Architecture](../../ARCHITECTURE_INSIGHTS.md)
