#!/bin/bash
# AeroMed Diagnostics Script
# Collects system information and container logs for troubleshooting
#
# Usage: ./diagnostics.sh [--output FILENAME]

OUTPUT_DIR="${1:-.}"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
DIAG_DIR="$OUTPUT_DIR/aeromed-diagnostics-$TIMESTAMP"

echo "========================================"
echo "AeroMed Diagnostics Script"
echo "========================================"
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "✗ Error: docker-compose is not installed"
    exit 1
fi

# Create diagnostics directory
mkdir -p "$DIAG_DIR"
echo "Collecting diagnostics..."
echo "Output: $DIAG_DIR"
echo ""

# System Information
echo "System Information"
echo "---------"
echo "Date: $(date)" | tee "$DIAG_DIR/system-info.txt"
echo "Hostname: $(hostname)" >> "$DIAG_DIR/system-info.txt"
echo "Disk Space:" >> "$DIAG_DIR/system-info.txt"
df -h >> "$DIAG_DIR/system-info.txt"
echo "" >> "$DIAG_DIR/system-info.txt"
echo "Memory:" >> "$DIAG_DIR/system-info.txt"
free -h >> "$DIAG_DIR/system-info.txt" 2>/dev/null || vm_stat >> "$DIAG_DIR/system-info.txt" 2>/dev/null
echo "✓ System information captured"

# Docker Information
echo ""
echo "Docker Information"
echo "---------"
{
    echo "Docker Version:"
    docker --version
    echo ""
    echo "Docker Compose Version:"
    docker-compose --version
    echo ""
    echo "Docker Disk Usage:"
    docker system df
} | tee "$DIAG_DIR/docker-info.txt"
echo "✓ Docker information captured"

# Service Status
echo ""
echo "Service Status"
echo "---------"
docker-compose ps | tee "$DIAG_DIR/service-status.txt"
echo "✓ Service status captured"

# Container Logs
echo ""
echo "Container Logs"
echo "---------"

if docker-compose ps --services 2>/dev/null | grep -q ollama; then
    echo "Collecting Ollama logs..."
    docker-compose logs ollama > "$DIAG_DIR/logs-ollama.txt" 2>&1
    echo "✓ Ollama logs captured"
fi

if docker-compose ps --services 2>/dev/null | grep -q aeromed; then
    echo "Collecting AeroMed API logs..."
    docker-compose logs aeromed > "$DIAG_DIR/logs-aeromed-api.txt" 2>&1
    echo "✓ AeroMed API logs captured"
fi

# API Health Check
echo ""
echo "API Health Check"
echo "---------"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "API is reachable" | tee "$DIAG_DIR/health-check.txt"
    curl -s http://localhost:8000/health | tee -a "$DIAG_DIR/health-check.txt"
    echo "✓ API health check passed"
else
    echo "API is NOT reachable" | tee "$DIAG_DIR/health-check.txt"
    echo "  Check logs: cat $DIAG_DIR/logs-aeromed-api.txt"
fi

# Ollama Models
echo ""
echo "Ollama Models"
echo "---------"
if docker exec aeromed-ollama ollama list > "$DIAG_DIR/models.txt" 2>&1; then
    echo "✓ Model list captured"
    cat "$DIAG_DIR/models.txt"
else
    echo "✗ Could not list models - Ollama may not be running"
fi

# Telemetry Data
echo ""
echo "Telemetry Data"
echo "---------"
if docker exec aeromed-api ls -la /app/.telemetry > "$DIAG_DIR/telemetry-files.txt" 2>&1; then
    echo "✓ Telemetry files captured"
    head -20 "$DIAG_DIR/telemetry-files.txt"
else
    echo "⚠ Could not access telemetry directory"
fi

# Volume Information
echo ""
echo "Volume Information"
echo "---------"
{
    echo "Docker Volumes:"
    docker volume ls | grep aeromed
    echo ""
    echo "Volume Details:"
    for vol in aeromed-data aeromed-telemetry ollama-models; do
        if docker volume inspect "$vol" > /dev/null 2>&1; then
            echo "Volume: $vol"
            docker volume inspect "$vol"
            echo ""
        fi
    done
} | tee "$DIAG_DIR/volumes.txt"
echo "✓ Volume information captured"

# Python Dependencies
echo ""
echo "Python Dependencies"
echo "---------"
if docker exec aeromed-api python -m pip freeze > "$DIAG_DIR/python-dependencies.txt" 2>&1; then
    echo "✓ Python dependencies captured (first 20 lines):"
    head -20 "$DIAG_DIR/python-dependencies.txt"
else
    echo "⚠ Could not capture Python dependencies"
fi

# Environment Variables
echo ""
echo "Environment Variables"
echo "---------"
docker-compose config 2>/dev/null | grep -A 50 "environment:" > "$DIAG_DIR/environment.txt" 2>&1
echo "✓ Environment variables captured"

# Network Information
echo ""
echo "Network Information"
echo "---------"
{
    echo "Docker Networks:"
    docker network ls | grep aeromed
    echo ""
    if docker network inspect aeromed-network > /dev/null 2>&1; then
        echo "Network Details:"
        docker network inspect aeromed-network
    fi
} | tee "$DIAG_DIR/network.txt"
echo "✓ Network information captured"

# Create Summary
echo ""
echo "Creating Summary"
echo "---------"
{
    echo "AeroMed Diagnostics Summary"
    echo "Generated: $(date)"
    echo ""
    echo "System:"
    echo "  Disk: $(df . | tail -1 | awk '{print $4 "KB available"}')"
    echo ""
    echo "Docker:"
    echo "  Version: $(docker --version)"
    echo ""
    echo "Services:"
    docker-compose ps --format "table {{.Service}}\t{{.Status}}"
    echo ""
    echo "Health:"
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "  API: ✓ Healthy"
    else
        echo "  API: ✗ Unhealthy"
    fi
    echo ""
    echo "Files Generated:"
    ls -1 "$DIAG_DIR"
} | tee "$DIAG_DIR/SUMMARY.txt"

echo ""
echo "========================================"
echo "Diagnostics Complete"
echo "========================================"
echo ""
echo "Output saved to: $DIAG_DIR"
echo ""
echo "Review these files:"
echo "  - SUMMARY.txt (overview)"
echo "  - service-status.txt (container status)"
echo "  - logs-aeromed-api.txt (API errors)"
echo "  - logs-ollama.txt (model errors)"
echo "  - health-check.txt (API reachability)"
echo ""
echo "To share diagnostics:"
echo "  tar -czf aeromed-diagnostics.tar.gz $DIAG_DIR"
echo ""
