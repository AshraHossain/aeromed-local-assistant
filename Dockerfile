# AeroMed Local Assistant - Production Docker Image
# Privacy-first, offline AI for regulated industries (aviation, healthcare, defense)
#
# Build: docker build -t aeromed:latest .
# Run: docker run -p 8000:8000 -v aeromed-models:/root/.ollama aeromed:latest
#
# For air-gapped deployment:
# - Mount pre-pulled Ollama models via volumes
# - No internet access required after startup
# - All processing happens locally

FROM python:3.11-slim

# Metadata
LABEL maintainer="AeroMed Project"
LABEL description="Privacy-first, offline AI assistant for regulated industries"
LABEL version="0.1.0"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY . /app/

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Create directories for runtime data
RUN mkdir -p /app/.telemetry /app/data

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV AEROMED_LOG_LEVEL=info
ENV AEROMED_TEMPERATURE=0.0
ENV AEROMED_MAX_TOKENS=500
ENV AEROMED_DUCKDB_PATH=/app/data/telemetry.duckdb

# Ollama configuration
# For air-gapped: Mount Ollama models via volume to /root/.ollama
ENV OLLAMA_BASE_URL=http://localhost:11434

# Entry point
CMD ["python", "-m", "uvicorn", "src.inference.api:app", "--host", "0.0.0.0", "--port", "8000"]
