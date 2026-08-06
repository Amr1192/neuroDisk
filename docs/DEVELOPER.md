# Developer Guide

## Code Architecture

### Backend Layers

1. **API Routes** (`app/api/v1/`) — HTTP handlers, request validation
2. **Services** (`app/services/`) — Business logic orchestration
3. **Repositories** (`app/repositories/`) — Data access abstraction
4. **Models** (`app/models/`) — SQLAlchemy ORM entities
5. **AI** (`app/ai/`) — LangGraph agent and RAG pipeline

### Frontend Structure

1. **Pages** (`src/app/`) — Next.js App Router pages
2. **Components** (`src/components/`) — Reusable UI components
3. **Stores** (`src/stores/`) — Zustand state management
4. **API Client** (`src/lib/api/`) — Axios HTTP client

## Adding a New API Endpoint

1. Create Pydantic schema in `app/schemas/`
2. Add repository method if needed
3. Implement service logic
4. Create route in `app/api/v1/`
5. Register router in `app/api/v1/router.py`
6. Add frontend API method in `src/lib/api/client.ts`

## Adding a Document Parser

1. Implement `DocumentParser` protocol in `app/ai/rag/parsers.py`
2. Register in `ParserRegistry._parsers`
3. Add extension to `ALLOWED_EXTENSIONS` in document service

## Running Tests

```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm run lint && npm run build
```

## Database Migrations

```bash
# Create migration
cd backend && alembic revision --autogenerate -m "description"

# Apply
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Code Style

- **Python:** Type hints required, async/await for I/O
- **TypeScript:** Strict mode, Zod for runtime validation
- **Commits:** Conventional commits (feat, fix, docs, etc.)

## AI Agent Development

The agent graph is in `app/ai/agent/graph.py`. To add a new tool:

1. Create tool function in `app/ai/tools/`
2. Add node to the LangGraph state machine
3. Update routing logic in `_route_after_plan`
4. Add reflection criteria if needed

## Environment Setup

See [Installation Guide](INSTALLATION.md) for full setup instructions.
