# Deployment Guide

## Production Architecture

```
Internet → Nginx (TLS) → Frontend (Next.js) + Backend (FastAPI)
                              ↓                    ↓
                         PostgreSQL + pgvector    Redis
                              ↓
                         S3 / R2 Storage
```

## Docker Production

```bash
# Build production images
docker compose -f docker-compose.prod.yml build

# Deploy
docker compose -f docker-compose.prod.yml up -d
```

## Environment Variables (Production)

```env
DEBUG=false
SECRET_KEY=<generate-with-openssl-rand-hex-32>
DATABASE_URL=postgresql+asyncpg://user:pass@db-host:5432/neuradesk
REDIS_URL=redis://redis-host:6379/0
OPENAI_API_KEY=sk-...
STORAGE_BACKEND=s3
AWS_S3_BUCKET=neuradesk-uploads
FRONTEND_URL=https://app.neuradesk.com
BACKEND_URL=https://api.neuradesk.com
CORS_ORIGINS=["https://app.neuradesk.com"]
```

## Nginx TLS Configuration

Add SSL certificates and update nginx config:

```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/letsencrypt/live/neuradesk.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/neuradesk.com/privkey.pem;
    # ... proxy config
}
```

## Database Migrations

```bash
# Always run migrations before deploying new backend version
docker compose exec backend alembic upgrade head
```

## Health Checks

- Liveness: `GET /api/v1/health/live`
- Readiness: `GET /api/v1/health/ready`
- Full health: `GET /api/v1/health`

## Monitoring

- Backend logs: structured JSON via structlog
- Audit logs: stored in PostgreSQL `audit_logs` table
- Admin dashboard: `/dashboard/admin` for system metrics

## Scaling

- **Backend:** Horizontal scaling behind load balancer (stateless)
- **Database:** Read replicas for analytics queries
- **Storage:** S3/R2 for file uploads (configure via `STORAGE_BACKEND`)
- **Redis:** Required for production rate limiting at scale

## Backup

```bash
# Database backup
pg_dump -h localhost -U neuradesk neuradesk > backup.sql

# Storage backup (S3)
aws s3 sync s3://neuradesk-uploads s3://neuradesk-backups
```
