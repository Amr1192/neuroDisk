# NeuraDesk

**Your intelligent second brain for documents, research, and productivity.**

NeuraDesk is a production-grade AI research workspace SaaS application built with Next.js 15, FastAPI, LangGraph, and PostgreSQL + pgvector.

![NeuraDesk](docs/assets/banner.png)

## Features

- **Document Intelligence** — Upload PDF, DOCX, TXT, Markdown, CSV, PowerPoint, and URLs
- **RAG Pipeline** — Parse, chunk, embed, and semantically search your documents
- **AI Agent** — LangGraph multi-step agent with planning, retrieval, reflection, and tool calling
- **Grounded Chat** — Source citations, confidence scores, anti-hallucination guardrails
- **Workspace** — Projects, collections, bookmarks, saved prompts, conversation history
- **Admin Dashboard** — User management, analytics, audit logs, system health
- **Enterprise Security** — JWT + refresh tokens, RBAC, rate limiting, CORS, input validation

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS, shadcn/ui, Framer Motion |
| Backend | FastAPI, Python 3.12, SQLAlchemy 2.0, Alembic, Pydantic |
| AI | LangGraph, LangChain, OpenAI GPT-4o, text-embedding-3-small |
| Database | PostgreSQL 16 + pgvector |
| Cache | Redis |
| DevOps | Docker, Docker Compose, Nginx, GitHub Actions |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.12+ (for local backend dev)
- OpenAI API key

### 1. Clone and configure

```bash
git clone https://github.com/your-org/neuradesk.git
cd neuradesk
cp .env.example .env
# Edit .env and set OPENAI_API_KEY
```

### 2. Start with Docker

```bash
docker compose up -d
```

Services:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/v1
- API Docs: http://localhost:8000/api/docs

### 3. Run migrations and seed

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed_data.py
```

### 4. Login

| Account | Email | Password |
|---------|-------|----------|
| Admin | admin@neuradesk.app | Admin123! |
| Demo | demo@neuradesk.app | Demo123! |

## Local Development

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_data.py
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
neuradesk/
├── docs/           # Architecture, API, database docs
├── frontend/       # Next.js 15 application
├── backend/        # FastAPI application
│   ├── app/
│   │   ├── ai/     # LangGraph agent + RAG pipeline
│   │   ├── api/    # REST API routes
│   │   ├── models/ # SQLAlchemy models
│   │   ├── services/
│   │   └── storage/
│   └── alembic/    # Database migrations
├── infrastructure/ # Nginx, production configs
├── scripts/        # Setup and seed scripts
└── docker-compose.yml
```

## Documentation

- [Product Vision](docs/PRODUCT_VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database Design](docs/DATABASE.md)
- [API Reference](docs/API.md)
- [UI Design System](docs/UI_DESIGN.md)
- [AI Agent Design](docs/AGENT_DESIGN.md)
- [RAG Pipeline](docs/RAG_FLOW.md)
- [Development Roadmap](docs/ROADMAP.md)
- [Installation Guide](docs/INSTALLATION.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## API Overview

Base URL: `/api/v1`

| Resource | Endpoints |
|----------|-----------|
| Auth | register, login, refresh, logout, forgot/reset password |
| Documents | upload, list, get, delete, URL import |
| Chats | create, list, send message (triggers AI agent) |
| Search | semantic vector search |
| Projects | CRUD |
| Analytics | overview, usage stats |
| Admin | users, analytics, logs |

Full API docs available at `/api/docs` when running.

## License


