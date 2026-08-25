#!/bin/bash
# AeroMed Deployment Start Script
# Validates environment and starts Docker Compose deployment
#
# Usage: ./start-deployment.sh [options]
# Options:
#   --env-file FILE    Use custom .env file
#   --detach           Start in background (default)
#   --logs             Show logs after starting

set -e

# Configuration
ENV_FILE="${1:-.env}"
DETACH="true"
SHOW_LOGS="false"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --env-file)
            ENV_FILE="$2"
            shift 2
            ;;
        --no-detach)
            DETACH="false"
            shift
            ;;
        --logs)
            SHOW_LOGS="true"
            shift
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo "========================================"
echo "AeroMed Deployment Start Script"
echo "========================================"
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "✗ Error: docker-compose is not installed"
    echo "  Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if docker daemon is running
if ! docker info &> /dev/null; then
    echo "✗ Error: Docker daemon is not running"
    echo "  Start Docker and try again"
    exit 1
fi

# Validate docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "✗ Error: docker-compose.yml not found"
    echo "  Run this script from the project root directory"
    exit 1
fi

# Check .env file if provided
if [ "$ENV_FILE" != ".env" ] && [ ! -f "$ENV_FILE" ]; then
    echo "⚠ Warning: $ENV_FILE not found, using defaults from docker-compose.yml"
    ENV_FILE=""
fi

echo "Pre-deployment Checks"
echo "---------"

# Check disk space
DISK_AVAILABLE=$(df . | tail -1 | awk '{print $4}')
DISK_NEEDED=15000000  # 15GB in KB

if [ "$DISK_AVAILABLE" -lt "$DISK_NEEDED" ]; then
    echo "⚠ Warning: Less than 15GB disk space available"
    echo "  Available: $(numfmt --to=iec-i --suffix=B $((DISK_AVAILABLE * 1024)) 2>/dev/null || echo ${DISK_AVAILABLE}KB)"
fi

# Check if models are available
if docker-compose ps ollama 2>/dev/null | grep -q "Up\|healthy"; then
    echo "✓ Ollama service already running"
else
    echo "→ Ollama will start with docker-compose"
fi

# Check if containers already running
if docker-compose ps 2>/dev/null | grep -q "Up"; then
    echo "⚠ Warning: Containers already running"
    echo "  Run 'docker-compose down' to stop first, or 'docker-compose restart' to restart"
fi

echo ""
echo "Starting Deployment"
echo "---------"

if [ -n "$ENV_FILE" ]; then
    echo "Using environment file: $ENV_FILE"
    COMPOSE_CMD="docker-compose --env-file $ENV_FILE up"
else
    COMPOSE_CMD="docker-compose up"
fi

if [ "$DETACH" = "true" ]; then
    COMPOSE_CMD="$COMPOSE_CMD -d"
    echo "Starting in background..."
    $COMPOSE_CMD

    echo ""
    echo "Services starting. Waiting for health checks..."
    sleep 5

    # Wait for services to be healthy
    MAX_WAIT=60
    ELAPSED=0

    while [ $ELAPSED -lt $MAX_WAIT ]; do
        STATUS=$(docker-compose ps --format json 2>/dev/null | grep -c '"State":"running"' || echo "0")

        if [ "$STATUS" = "2" ]; then
            echo "✓ Services started"
            break
        fi

        echo "→ Waiting for services to start... ($ELAPSED/$MAX_WAIT seconds)"
        sleep 2
        ELAPSED=$((ELAPSED + 2))
    done

    echo ""
    echo "========================================"
    echo "Deployment Status"
    echo "========================================"
    docker-compose ps

    echo ""
    echo "Health Check"
    echo "---------"

    # Wait for health endpoint
    MAX_HEALTH_WAIT=30
    HEALTH_ELAPSED=0

    while [ $HEALTH_ELAPSED -lt $MAX_HEALTH_WAIT ]; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            echo "✓ API health check passed"
            break
        fi
        echo "→ Waiting for API to be ready... ($HEALTH_ELAPSED/$MAX_HEALTH_WAIT seconds)"
        sleep 1
        HEALTH_ELAPSED=$((HEALTH_ELAPSED + 1))
    done

    if [ $HEALTH_ELAPSED -ge $MAX_HEALTH_WAIT ]; then
        echo "⚠ API health check timeout"
        echo "  Check logs with: docker-compose logs aeromed-api"
    fi

else
    echo "Starting with logs..."
    $COMPOSE_CMD
fi

echo ""
echo "========================================"
echo "Next Steps"
echo "========================================"
echo ""
echo "View logs:"
echo "  docker-compose logs --follow"
echo ""
echo "Test the API:"
echo "  curl http://localhost:8000/health"
echo ""
echo "Run benchmarks:"
echo "  docker exec -it aeromed-api python benchmark_models.py"
echo ""
echo "Stop deployment:"
echo "  docker-compose down"
echo ""

if [ "$SHOW_LOGS" = "true" ]; then
    echo "========================================"
    echo "Live Logs"
    echo "========================================"
    docker-compose logs --follow
fi
