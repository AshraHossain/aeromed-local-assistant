# AeroMed Deployment Scripts

This directory contains helper scripts for deploying AeroMed in development and production environments.

## Scripts Overview

### 1. `prepare-models.sh` (Linux/macOS)
Pre-pulls Ollama models for air-gapped deployment.

**When to use:** On a machine with internet access before deploying to an isolated environment.

**Usage:**
```bash
./prepare-models.sh
```

**What it does:**
- Checks if Ollama is installed and running
- Pulls three models: llama2, mistral, phi
- Verifies all models are cached locally
- Shows next steps for deployment

**Requirements:**
- Ollama installed and running
- Internet connectivity
- ~12GB free disk space

**Example:**
```bash
$ ./prepare-models.sh
========================================
AeroMed Model Preparation Script
========================================

Starting model pull...

Pulling llama2...
✓ llama2 pulled successfully

Pulling mistral...
✓ mistral pulled successfully

Pulling phi...
✓ phi pulled successfully

========================================
Verification
========================================

NAME      	ID          	SIZE  	MODIFIED
llama2    	abc123...   	3.8GB 	2 minutes ago
mistral   	def456...   	5.1GB 	1 minute ago
phi       	ghi789...   	2.6GB 	30 seconds ago

✓ All models ready for deployment
```

---

### 2. `start-deployment.sh` (Linux/macOS)
Starts Docker Compose deployment with validation and health checks.

**When to use:** To deploy AeroMed containers with automatic health verification.

**Usage:**
```bash
# Default: start in background
./start-deployment.sh

# Start with custom environment file
./start-deployment.sh --env-file production.env

# Start in foreground with logs
./start-deployment.sh --no-detach

# Start and show logs
./start-deployment.sh --logs
```

**Features:**
- Validates Docker and docker-compose installation
- Checks disk space (warns if < 15GB)
- Pre-flight health checks
- Waits for services to be healthy
- Shows deployment status
- Provides next steps

**Example:**
```bash
$ ./start-deployment.sh
========================================
AeroMed Deployment Start Script
========================================

Pre-deployment Checks
---------
✓ Ollama service already running

Starting Deployment
---------
Starting in background...
Services starting. Waiting for health checks...
→ Waiting for services to start... (2/60 seconds)
→ Waiting for services to start... (4/60 seconds)
✓ Services started

========================================
Deployment Status
========================================
NAME            COMMAND                 STATE           PORTS
aeromed-api     python -m uvicorn...    Up (healthy)    0.0.0.0:8000->8000/tcp
aeromed-ollama  /bin/sh -c ollama s...  Up (healthy)    0.0.0.0:11434->11434/tcp

Health Check
---------
✓ API health check passed

========================================
Next Steps
========================================

View logs:
  docker-compose logs --follow

Test the API:
  curl http://localhost:8000/health

Run benchmarks:
  docker exec -it aeromed-api python benchmark_models.py

Stop deployment:
  docker-compose down
```

---

### 3. `start-deployment.bat` (Windows)
Windows batch file version of the deployment script.

**When to use:** On Windows systems to start Docker Compose deployment.

**Usage:**
```cmd
start-deployment.bat
start-deployment.bat --env-file production.env
```

**Features:**
- Validates Docker installation
- Checks if docker-compose.yml exists
- Starts services in background
- Monitors health endpoint
- Provides next steps

---

### 4. `diagnostics.sh` (Linux/macOS)
Collects comprehensive diagnostics for troubleshooting.

**When to use:** When deployment fails or you need to debug issues.

**Usage:**
```bash
# Default: create diagnostics in current directory
./diagnostics.sh

# Specify output directory
./diagnostics.sh /tmp
```

**What it collects:**
- System information (disk, memory, hostname)
- Docker version and disk usage
- Service status and logs
- API health check
- Ollama model list
- Telemetry data
- Volume information
- Python dependencies
- Environment variables
- Network configuration

**Output:**
Creates directory: `aeromed-diagnostics-YYYYMMDD-HHMMSS/`

**Files generated:**
- `SUMMARY.txt` - Overview of diagnostics
- `system-info.txt` - System specifications
- `docker-info.txt` - Docker version and usage
- `service-status.txt` - Container status
- `logs-aeromed-api.txt` - API container logs
- `logs-ollama.txt` - Ollama container logs
- `health-check.txt` - API health check results
- `models.txt` - Available Ollama models
- `telemetry-files.txt` - Telemetry directory contents
- `volumes.txt` - Docker volume information
- `python-dependencies.txt` - Python package versions
- `environment.txt` - Environment variables
- `network.txt` - Network configuration

**Example:**
```bash
$ ./diagnostics.sh
========================================
AeroMed Diagnostics Script
========================================

Collecting diagnostics...
Output: ./aeromed-diagnostics-20240522-143022

System Information
---------
Date: Thu May 22 14:30:22 UTC 2024
Hostname: aeromed-prod-01
Disk Space:
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       100G   45G   55G  45% /
✓ System information captured

Docker Information
---------
Docker Version: Docker version 24.0.5, build a1a71a3
Docker Compose Version: Docker Compose version v2.20.2
✓ Docker information captured

Service Status
---------
NAME            COMMAND                 STATE           PORTS
aeromed-api     python -m uvicorn...    Up (healthy)    0.0.0.0:8000->8000/tcp
aeromed-ollama  /bin/sh -c ollama s...  Up (healthy)    0.0.0.0:11434->11434/tcp
✓ Service status captured

[... more diagnostics collected ...]

======================================
Diagnostics Complete
======================================

Output saved to: ./aeromed-diagnostics-20240522-143022

Review these files:
  - SUMMARY.txt (overview)
  - service-status.txt (container status)
  - logs-aeromed-api.txt (API errors)
  - logs-ollama.txt (model errors)
  - health-check.txt (API reachability)

To share diagnostics:
  tar -czf aeromed-diagnostics.tar.gz ./aeromed-diagnostics-20240522-143022
```

---

## Common Workflows

### Deployment to Air-Gapped Environment

1. **On machine with internet:**
   ```bash
   ./prepare-models.sh
   ```
   - Pulls all three models
   - Verifies they're cached

2. **Copy to target environment:**
   - Copy the entire `aeromed/` directory
   - Models are cached in `~/.ollama/models`

3. **On air-gapped machine:**
   ```bash
   ./start-deployment.sh
   ```
   - Starts services
   - No internet required (models are local)

### Troubleshooting Failed Deployment

1. **Collect diagnostics:**
   ```bash
   ./diagnostics.sh
   ```

2. **Review key files:**
   ```bash
   cat aeromed-diagnostics-*/SUMMARY.txt
   cat aeromed-diagnostics-*/logs-aeromed-api.txt
   cat aeromed-diagnostics-*/health-check.txt
   ```

3. **Check common issues:**
   - Disk space: `df -h`
   - Docker running: `docker ps`
   - Port conflicts: `netstat -tuln | grep 8000`
   - Ollama models: `docker exec aeromed-ollama ollama list`

### Development with Live Logs

```bash
./start-deployment.sh --no-detach
```

Starts services in foreground with logs streaming directly to terminal. Useful for development and debugging.

### Custom Environment Configuration

1. **Create `.env` file:**
   ```env
   AEROMED_LOG_LEVEL=debug
   AEROMED_TEMPERATURE=0.3
   AEROMED_MAX_TOKENS=1000
   ```

2. **Deploy with custom config:**
   ```bash
   ./start-deployment.sh --env-file .env
   ```

---

## Platform-Specific Notes

### Linux/macOS
All bash scripts require execute permission:
```bash
chmod +x prepare-models.sh
chmod +x start-deployment.sh
chmod +x diagnostics.sh
```

### Windows
Batch files (`.bat`) run directly from Command Prompt or PowerShell:
```cmd
start-deployment.bat
```

For bash scripts on Windows, use:
- Windows Subsystem for Linux (WSL2)
- Git Bash
- MinGW
- Docker Desktop with integrated shell

---

## Troubleshooting Script Execution

### "Permission denied" on Linux/macOS
```bash
chmod +x *.sh
```

### "ollama: command not found"
Ollama not installed or not in PATH:
```bash
# macOS
brew install ollama

# Linux
curl https://ollama.ai/install.sh | sh
```

### "docker-compose: command not found"
Docker Compose not installed:
```bash
# Install Docker Desktop (includes Compose v2)
# Or install standalone:
pip install docker-compose
```

### Script hangs on health check
Services may be taking longer to start:
- Check logs: `docker-compose logs`
- Increase wait timeout in script
- Verify disk space

---

## Integration with CI/CD

Scripts can be used in continuous deployment pipelines:

```bash
#!/bin/bash
set -e

# Prepare models
./scripts/prepare-models.sh

# Start deployment
./scripts/start-deployment.sh

# Run tests
docker exec -it aeromed-api python -m pytest

# Collect diagnostics if failed
if [ $? -ne 0 ]; then
    ./scripts/diagnostics.sh /tmp/failure-report
fi
```

---

## Support

For issues with scripts:

1. Run diagnostics: `./diagnostics.sh`
2. Check logs: `docker-compose logs`
3. Review DEPLOYMENT.md for detailed guidance
4. Verify all prerequisites are installed

See `../DEPLOYMENT.md` for complete deployment documentation.
