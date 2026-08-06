import uuid
from dataclasses import dataclass
from typing import Any, Optional

from langchain_openai import OpenAIEmbeddings
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.parsers import ParserRegistry, TextChunker
from app.config import get_settings
from app.core.logging import get_logger
from app.models.document import ChunkEmbedding, DocumentChunk
from app.services.document_service import DocumentService
from app.storage.backend import get_storage_backend

settings = get_settings()
logger = get_logger(__name__)


@dataclass
class RetrievedChunk:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    content: str
    relevance_score: float
    page_number: Optional[int] = None
    metadata: dict[str, Any] | None = None


class EmbeddingService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            dimensions=settings.OPENAI_EMBEDDING_DIMENSIONS,
            api_key=settings.OPENAI_API_KEY or "sk-placeholder",
        )

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return await self.embeddings.aembed_documents(texts)

    async def embed_query(self, query: str) -> list[float]:
        return await self.embeddings.aembed_query(query)


class RAGPipeline:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.parser_registry = ParserRegistry()
        self.chunker = TextChunker(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )
        self.embedding_service = EmbeddingService()
        self.storage = get_storage_backend()
        self.doc_service = DocumentService(session)

    async def process_document(self, document_id: uuid.UUID) -> None:
        from app.repositories.content import DocumentRepository

        repo = DocumentRepository(self.session)
        doc = await repo.get_by_id(document_id)
        if not doc:
            return

        try:
            await self.doc_service.mark_processing(document_id)

            # Make reprocessing idempotent: clear any chunks from a previous
            # (possibly interrupted) run before regenerating them. Embeddings are
            # removed via the FK cascade on document_chunks.
            from sqlalchemy import delete

            await self.session.execute(
                delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
            )

            if doc.source_url:
                parsed = self.parser_registry.parse_url(doc.source_url)
            else:
                content = await self.storage.get(doc.storage_path)
                parsed = self.parser_registry.parse_file(content, doc.filename)

            chunks_data = self.chunker.chunk_text(parsed.content, parsed.pages)

            if not chunks_data:
                await self.doc_service.mark_failed(document_id, "No content extracted")
                return

            texts = [c["content"] for c in chunks_data]
            embeddings = await self.embedding_service.embed_texts(texts)

            for chunk_data, embedding in zip(chunks_data, embeddings):
                chunk = DocumentChunk(
                    document_id=document_id,
                    chunk_index=chunk_data["chunk_index"],
                    content=chunk_data["content"],
                    token_count=chunk_data["token_count"],
                    page_number=chunk_data.get("page_number"),
                    metadata_=chunk_data.get("metadata", {}),
                )
                self.session.add(chunk)
                await self.session.flush()

                chunk_embedding = ChunkEmbedding(
                    chunk_id=chunk.id,
                    embedding=embedding,
                    model=settings.OPENAI_EMBEDDING_MODEL,
                )
                self.session.add(chunk_embedding)

            await self.doc_service.mark_ready(
                document_id,
                page_count=parsed.page_count,
                word_count=parsed.word_count,
            )
            self._notify(
                doc.user_id,
                type_="document_ready",
                title="Document ready",
                message=f"'{doc.title}' has finished processing and is ready to use.",
            )
            logger.info("document_processed", document_id=str(document_id), chunks=len(chunks_data))

        except Exception as e:
            logger.error("document_processing_failed", document_id=str(document_id), error=str(e))
            await self.doc_service.mark_failed(document_id, str(e))
            self._notify(
                doc.user_id,
                type_="document_failed",
                title="Document processing failed",
                message=f"'{doc.title}' could not be processed.",
            )

    def _notify(self, user_id: uuid.UUID, type_: str, title: str, message: str) -> None:
        from app.models.user_data import Notification

        self.session.add(
            Notification(user_id=user_id, type=type_, title=title, message=message)
        )

    async def search(
        self,
        query: str,
        user_id: uuid.UUID,
        project_id: Optional[uuid.UUID] = None,
        top_k: int = 10,
    ) -> list[RetrievedChunk]:
        if isinstance(user_id, str):
            user_id = uuid.UUID(user_id)
        if isinstance(project_id, str):
            project_id = uuid.UUID(project_id)

        # If embedding fails (e.g. missing/invalid OpenAI key), degrade to keyword search
        # instead of returning a 500 to the caller.
        try:
            query_embedding = await self.embedding_service.embed_query(query)
        except Exception as exc:
            logger.warning("embedding_failed_fallback_to_text", error=str(exc))
            return await self._fallback_search(query, user_id, project_id, top_k)

        embedding_str = f"[{','.join(str(v) for v in query_embedding)}]"

        sql = text("""
            SELECT
                dc.id as chunk_id,
                dc.document_id,
                dc.content,
                dc.page_number,
                dc.metadata,
                d.title as document_title,
                1 - (ce.embedding <=> CAST(:query_embedding AS vector)) as relevance_score
            FROM chunk_embeddings ce
            JOIN document_chunks dc ON ce.chunk_id = dc.id
            JOIN documents d ON dc.document_id = d.id
            WHERE d.user_id = CAST(:user_id AS uuid)
              AND d.status = 'ready'
              AND (CAST(:project_id AS uuid) IS NULL OR d.project_id = CAST(:project_id AS uuid))
            ORDER BY ce.embedding <=> CAST(:query_embedding AS vector)
            LIMIT :top_k
        """)

        try:
            result = await self.session.execute(
                sql,
                {
                    "query_embedding": embedding_str,
                    "user_id": str(user_id),
                    "project_id": str(project_id) if project_id else None,
                    "top_k": top_k,
                },
            )
            rows = result.fetchall()
        except Exception as exc:
            logger.warning("vector_search_failed", error=str(exc))
            # The failed statement aborts the current transaction; roll it back so the
            # keyword fallback can run on a clean transaction.
            await self.session.rollback()
            return await self._fallback_search(query, user_id, project_id, top_k)

        return [
            RetrievedChunk(
                chunk_id=row.chunk_id,
                document_id=row.document_id,
                document_title=row.document_title,
                content=row.content,
                relevance_score=float(row.relevance_score),
                page_number=row.page_number,
                metadata=row.metadata,
            )
            for row in rows
        ]

    async def _fallback_search(
        self,
        query: str,
        user_id: uuid.UUID,
        project_id: Optional[uuid.UUID],
        top_k: int,
    ) -> list[RetrievedChunk]:
        from sqlalchemy import select
        from app.models.document import Document, DocumentChunk

        stmt = (
            select(DocumentChunk, Document)
            .join(Document)
            .where(Document.user_id == user_id, Document.status == "ready")
            .where(DocumentChunk.content.ilike(f"%{query[:100]}%"))
            .limit(top_k)
        )
        if project_id:
            stmt = stmt.where(Document.project_id == project_id)

        result = await self.session.execute(stmt)
        rows = result.all()
        return [
            RetrievedChunk(
                chunk_id=chunk.id,
                document_id=doc.id,
                document_title=doc.title,
                content=chunk.content,
                relevance_score=0.5,
                page_number=chunk.page_number,
            )
            for chunk, doc in rows
        ]

    def compress_context(
        self, chunks: list[RetrievedChunk], max_tokens: int = 4000
    ) -> str:
        context_parts = []
        total_tokens = 0
        for chunk in chunks:
            part = f"[Source: {chunk.document_title}"
            if chunk.page_number:
                part += f", Page: {chunk.page_number}"
            part += f"]\n{chunk.content}\n"
            chunk_tokens = len(part.split()) * 1.3
            if total_tokens + chunk_tokens > max_tokens:
                break
            context_parts.append(part)
            total_tokens += chunk_tokens
        return "\n---\n".join(context_parts)
