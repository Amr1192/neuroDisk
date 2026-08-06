from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.database import get_db
from app.core.logging import get_logger
from app.schemas import HealthResponse

router = APIRouter(prefix="/health", tags=["Health"])
settings = get_settings()
logger = get_logger(__name__)


async def _check_database(db: AsyncSession) -> bool:
    try:
        await db.execute(text("SELECT 1"))
        return True
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("health_db_check_failed", error=str(exc))
        return False


async def _check_redis() -> bool:
    try:
        import redis.asyncio as aioredis

        client = aioredis.from_url(settings.REDIS_URL, socket_connect_timeout=2)
        try:
            await client.ping()
            return True
        finally:
            await client.aclose()
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("health_redis_check_failed", error=str(exc))
        return False


@router.get("", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    db_ok = await _check_database(db)
    redis_ok = await _check_redis()
    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        version=settings.APP_VERSION,
        database="connected" if db_ok else "disconnected",
        redis="connected" if redis_ok else "disconnected",
    )


@router.get("/ready")
async def readiness(db: AsyncSession = Depends(get_db)):
    db_ok = await _check_database(db)
    return {"status": "ready" if db_ok else "not_ready"}


@router.get("/live")
async def liveness():
    return {"status": "alive"}
