import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.config import get_settings
from app.core.exceptions import NeuraDeskException
from app.core.logging import get_logger, setup_logging
from app.middleware.rate_limit import RateLimitMiddleware, RequestLoggingMiddleware

settings = get_settings()
logger = get_logger(__name__)


async def _recover_stuck_documents() -> None:
    """Reprocess documents left in 'pending'/'processing' after an interrupted run.

    Background processing is tied to the server process, so a restart (or dev
    reload) mid-ingestion can leave a document stuck. On startup we requeue them
    so they finish without manual intervention.
    """
    from sqlalchemy import select

    from app.ai.rag.pipeline import RAGPipeline
    from app.core.database import async_session_factory
    from app.models.document import Document

    try:
        async with async_session_factory() as session:
            result = await session.execute(
                select(Document.id).where(Document.status.in_(["pending", "processing"]))
            )
            doc_ids = list(result.scalars().all())

        if not doc_ids:
            return

        logger.info("recovering_stuck_documents", count=len(doc_ids))
        for doc_id in doc_ids:
            async with async_session_factory() as session:
                pipeline = RAGPipeline(session)
                await pipeline.process_document(doc_id)
                await session.commit()
    except Exception as exc:  # pragma: no cover - best-effort recovery
        logger.warning("document_recovery_failed", error=str(exc))


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    # Run recovery in the background so it never blocks startup / health checks.
    asyncio.create_task(_recover_stuck_documents())
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI Research Workspace API",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)
app.add_middleware(RequestLoggingMiddleware)


@app.exception_handler(NeuraDeskException)
async def neuradesk_exception_handler(request: Request, exc: NeuraDeskException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


app.include_router(api_router, prefix=settings.API_V1_PREFIX)
