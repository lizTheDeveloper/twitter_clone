#!/bin/bash

# Development start script for Twitter Clone
# Starts both backend and frontend with proper environment variable handling

set -e

echo "🚀 Starting Twitter Clone Development Environment"
echo "================================================"

# Function to cleanup background processes
cleanup() {
    echo "🛑 Shutting down development environment..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start backend
echo "🔧 Starting backend..."
cd backend
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Set default values
export PORT=${PORT:-8000}
export HOST=${HOST:-0.0.0.0}

echo "   Backend will run on ${HOST}:${PORT}"

# Start backend in background using uv
uv run python -m uvicorn app.main:app --host ${HOST} --port ${PORT} --reload &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Check if backend started successfully
if ! curl -s http://localhost:${PORT}/health > /dev/null; then
    echo "❌ Backend failed to start"
    cleanup
fi

echo "✅ Backend started successfully"

# Start frontend
echo "🎨 Starting frontend..."
cd ../frontend

# Load frontend environment variables
if [ -f .env.local ]; then
    export $(cat .env.local | grep -v '^#' | xargs)
fi

# Set default values
export PORT=${PORT:-3000}
export API_PORT=${API_PORT:-8000}

echo "   Frontend will run on port ${PORT}"
echo "   Frontend will connect to API on port ${API_PORT}"

# Start frontend in background
npm run dev &
FRONTEND_PID=$!

# Wait a moment for frontend to start
sleep 5

echo "✅ Frontend started successfully"
echo ""
echo "🌐 Development environment is ready!"
echo "   Frontend: http://localhost:${PORT}"
echo "   Backend API: http://localhost:${API_PORT}"
echo "   API Docs: http://localhost:${API_PORT}/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user to stop
wait
