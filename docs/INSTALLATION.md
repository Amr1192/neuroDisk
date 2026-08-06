# Installation Guide

## System Requirements

- **OS:** Linux, macOS, or Windows (with WSL2 recommended)
- **RAM:** 4GB minimum, 8GB recommended
- **Disk:** 2GB free space
- **Docker:** 24.0+ with Docker Compose v2

## Docker Installation (Recommended)

```bash
# 1. Clone repository
git clone https://github.com/your-org/neuradesk.git
cd neuradesk

# 2. Configure environment
cp .env.example .env
# Set OPENAI_API_KEY=sk-your-key

# 3. Start all services
docker compose up -d

# 4. Wait for PostgreSQL to be ready, then migrate
docker compose exec backend alembic upgrade head

# 5. Seed demo data
docker compose exec backend python scripts/seed_data.py

# 6. Open http://localhost:3000
```

## Manual Installation

### PostgreSQL with pgvector

```bash
# Using Docker for database only
docker run -d \
  --name neuradesk-db \
  -e POSTGRES_USER=neuradesk \
  -e POSTGRES_PASSWORD=neuradesk \
  -e POSTGRES_DB=neuradesk \
  -p 5432:5432 \
  pgvector/pgvector:pg16
```

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure
cp ../.env.example .env

# Migrate
alembic upgrade head
python scripts/seed_data.py

# Run
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local
npm run dev
```

## Verification

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@neuradesk.app","password":"Demo123!"}'
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| pgvector extension missing | Ensure using `pgvector/pgvector:pg16` image |
| OpenAI errors | Verify `OPENAI_API_KEY` in `.env` |
| CORS errors | Check `CORS_ORIGINS` includes frontend URL |
| Port conflicts | Change ports in `docker-compose.yml` |
