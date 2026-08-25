#!/bin/bash
# AeroMed Model Preparation Script
# Pre-pulls Ollama models for air-gapped deployment
#
# Usage: ./prepare-models.sh
# Run on a machine with internet access before deploying to air-gapped environment

set -e

echo "========================================"
echo "AeroMed Model Preparation Script"
echo "========================================"
echo ""

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "✗ Error: Ollama is not installed or not in PATH"
    echo "  Visit: https://ollama.ai to install Ollama"
    exit 1
fi

# Check if Ollama service is running
if ! ollama list &> /dev/null; then
    echo "✗ Error: Ollama service is not running"
    echo "  Start Ollama and try again"
    exit 1
fi

MODELS=("llama2" "mistral" "phi")
FAILED=0

echo "Starting model pull..."
echo ""

for model in "${MODELS[@]}"; do
    echo "Pulling $model..."

    if ollama pull "$model"; then
        echo "✓ $model pulled successfully"
    else
        echo "✗ Failed to pull $model"
        FAILED=$((FAILED + 1))
    fi
    echo ""
done

echo "========================================"
echo "Verification"
echo "========================================"
echo ""
ollama list

echo ""
if [ $FAILED -eq 0 ]; then
    echo "✓ All models ready for deployment"
    echo ""
    echo "Next steps:"
    echo "1. Copy aeromed/ folder to air-gapped environment"
    echo "2. Run: docker-compose up -d"
    echo "3. Test with: curl http://localhost:8000/health"
    exit 0
else
    echo "✗ $FAILED model(s) failed to pull"
    echo "  Check internet connection and try again"
    exit 1
fi
