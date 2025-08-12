#!/bin/bash

# Backend start script with environment variable support

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Set default values
export PORT=${PORT:-8000}
export HOST=${HOST:-0.0.0.0}

echo "Starting backend on ${HOST}:${PORT}"
echo "Environment: ${ENVIRONMENT:-development}"

# Start the server using uv
uv run python -m uvicorn app.main:app --host ${HOST} --port ${PORT} --reload
