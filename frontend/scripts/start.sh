#!/bin/bash

# Frontend start script with environment variable support

# Load environment variables
if [ -f .env.local ]; then
    export $(cat .env.local | grep -v '^#' | xargs)
fi

# Set default values
export PORT=${PORT:-3000}
export API_PORT=${API_PORT:-8000}

# Update API URL with correct port
export NEXT_PUBLIC_API_URL="http://localhost:${API_PORT}"
export NEXT_PUBLIC_WS_URL="ws://localhost:${API_PORT}/ws"

echo "Starting frontend on port ${PORT}"
echo "API URL: ${NEXT_PUBLIC_API_URL}"
echo "WebSocket URL: ${NEXT_PUBLIC_WS_URL}"

# Start the development server
npm run dev
