"""Reprocess any documents stuck in 'pending' or 'failed' state.

Usage (inside the backend container):
    python scripts/reprocess_pending.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402

from app.ai.rag.pipeline import RAGPipeline  # noqa: E402
from app.core.database import async_session_factory  # noqa: E402
from app.models.document import Document  # noqa: E402


async def main() -> None:
    async with async_session_factory() as session:
        stmt = select(Document).where(Document.status.in_(["pending", "failed", "processing"]))
        docs = (await session.execute(stmt)).scalars().all()
        print(f"Found {len(docs)} document(s) to reprocess")
        pipeline = RAGPipeline(session)
        for doc in docs:
            print(f"  -> processing {doc.title} ({doc.id})")
            await pipeline.process_document(doc.id)
            await session.commit()
        print("Done")


if __name__ == "__main__":
    asyncio.run(main())
