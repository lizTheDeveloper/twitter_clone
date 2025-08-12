# Twitter/Blue Sky Clone

A decentralized social media platform similar to Twitter and Blue Sky, built with modern web technologies and a focus on user privacy, content moderation, and extensibility.

## Tech Stack

- **Backend**: FastAPI (Python 3.11) with uv for environment management
- **Frontend**: Next.js with TypeScript
- **Database**: PostgreSQL with Redis for caching
- **File Storage**: Google Cloud Storage
- **Authentication**: JWT tokens
- **Real-time**: WebSocket connections
- **Styling**: Tailwind CSS with shadcn/ui components

## Project Structure

```
twitter_clone/
├── backend/                 # FastAPI backend application
├── frontend/               # Next.js frontend application
├── plans/                  # Project planning documents
├── devlog/                 # Development diary entries
├── scripts/                # Utility scripts
└── docs/                   # Documentation
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL
- Redis
- Google Cloud Storage account
- uv (Python package manager)

### Environment Variables

The application uses environment variables for configuration. Key variables include:

**Backend (.env):**
- `PORT`: Backend server port (default: 8000)
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: JWT secret key

**Frontend (.env.local):**
- `PORT`: Frontend server port (default: 3000)
- `API_PORT`: Backend API port (default: 8000)
- `NEXT_PUBLIC_API_URL`: Backend API URL

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies with uv:
   ```bash
   uv sync
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. Run database migrations:
   ```bash
   uv run python -m alembic upgrade head
   ```

5. Start the development server:
   ```bash
   # Option 1: Using the start script (recommended)
   ./scripts/start.sh
   
   # Option 2: Manual start
   source .env && uv run python -m uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your configuration
   ```

4. Start the development server:
   ```bash
   # Option 1: Using the start script (recommended)
   ./scripts/start.sh
   
   # Option 2: Manual start
   npm run dev
   ```

### Unified Development Environment

To start both backend and frontend together with proper environment variable handling:

```bash
# From the project root
./scripts/start-dev.sh
```

This script will:
- Start the backend on port 8000 (configurable via `PORT` env var)
- Start the frontend on port 3000 (configurable via `PORT` env var)
- Handle environment variable loading automatically
- Provide health checks and status information

## Development Phases

This project is being developed in phases. See [plans/plan.md](plans/plan.md) for the complete implementation plan.

**Current Phase**: Phase 1 - Project Foundation & Development Environment

## Contributing

1. Follow the development phases outlined in the plan
2. Write integration tests for new features
3. Use the centralized logging system
4. Follow the coding standards and conventions

## License

MIT License
