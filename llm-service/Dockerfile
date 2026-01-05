# Dockerfile for Ray Serve LLM Service
# This containerizes the LLM service for Kubernetes deployment

FROM rayproject/ray:2.49.0-py311

# Set working directory
WORKDIR /app

# Install system dependencies if needed
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY serve_config.yaml .

# Expose Ray Serve port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/-/health || exit 1

# Run Ray Serve with the config file
# Use --non-blocking to prevent the process from blocking
# Use --host 0.0.0.0 to allow external connections
CMD ["serve", "deploy", "/app/serve_config.yaml", "--non-blocking", "--host", "0.0.0.0"]

