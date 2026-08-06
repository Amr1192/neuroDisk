import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import NotFoundError, StorageQuotaError, ValidationError
from app.models.document import Document
from app.models.user_data import Notification
from app.repositories.content import DocumentRepository
from app.storage.backend import get_storage_backend

settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".pptx", ".ppt"}
MIME_MAP = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".csv": "text/csv",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
}


class DocumentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = DocumentRepository(session)
        self.storage = get_storage_backend()

    async def upload(
        self,
        user_id: uuid.UUID,
        file_content: bytes,
        filename: str,
        file_size: int,
        project_id: Optional[uuid.UUID] = None,
    ) -> Document:
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(f"File type {ext} not supported")

        max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if file_size > max_size:
            raise ValidationError(f"File exceeds {settings.MAX_FILE_SIZE_MB}MB limit")

        from app.repositories.user import UserRepository

        user = await UserRepository(self.session).get_by_id(user_id)
        if user and user.storage_used_bytes + file_size > user.storage_limit_bytes:
            raise StorageQuotaError()

        from io import BytesIO
        storage_path = await self.storage.save(
            BytesIO(file_content), filename, MIME_MAP.get(ext, "application/octet-stream")
        )

        doc = Document(
            user_id=user_id,
            project_id=project_id,
            title=Path(filename).stem,
            filename=filename,
            file_type=ext.lstrip("."),
            mime_type=MIME_MAP.get(ext, "application/octet-stream"),
            file_size_bytes=file_size,
            storage_path=storage_path,
            status="pending",
        )
        doc = await self.repo.create(doc)

        if user:
            user.storage_used_bytes += file_size

        notification = Notification(
            user_id=user_id,
            type="document",
            title="Document uploaded",
            message=f"'{doc.title}' is being processed",
            metadata_={"document_id": str(doc.id)},
        )
        self.session.add(notification)
        await self.session.flush()
        return doc

    async def import_url(
        self,
        user_id: uuid.UUID,
        url: str,
        project_id: Optional[uuid.UUID] = None,
        title: Optional[str] = None,
    ) -> Document:
        doc = Document(
            user_id=user_id,
            project_id=project_id,
            title=title or url,
            filename="webpage.html",
            file_type="url",
            mime_type="text/html",
            file_size_bytes=0,
            storage_path="",
            source_url=url,
            status="pending",
        )
        return await self.repo.create(doc)

    async def get(self, doc_id: uuid.UUID, user_id: uuid.UUID) -> Document:
        doc = await self.repo.get_by_id(doc_id)
        if not doc or doc.user_id != user_id:
            raise NotFoundError("Document")
        return doc

    async def list_documents(
        self,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
        project_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
    ) -> list[Document]:
        return await self.repo.get_by_user(user_id, skip, limit, project_id, status)

    async def count_documents(
        self,
        user_id: uuid.UUID,
        project_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
    ) -> int:
        return await self.repo.count_by_user(user_id, project_id, status)

    async def update(
        self, doc_id: uuid.UUID, user_id: uuid.UUID, **kwargs
    ) -> Document:
        doc = await self.get(doc_id, user_id)
        for key, value in kwargs.items():
            if value is not None and hasattr(doc, key):
                setattr(doc, key, value)
        return await self.repo.update(doc)

    async def delete(self, doc_id: uuid.UUID, user_id: uuid.UUID) -> None:
        doc = await self.get(doc_id, user_id)
        await self.storage.delete(doc.storage_path)

        from app.repositories.user import UserRepository

        user = await UserRepository(self.session).get_by_id(user_id)
        if user:
            user.storage_used_bytes = max(0, user.storage_used_bytes - doc.file_size_bytes)

        await self.repo.delete(doc)

    async def mark_processing(self, doc_id: uuid.UUID) -> Document:
        doc = await self.repo.get_by_id(doc_id)
        if doc:
            doc.status = "processing"
            return await self.repo.update(doc)
        raise NotFoundError("Document")

    async def mark_ready(
        self, doc_id: uuid.UUID, page_count: int = 0, word_count: int = 0
    ) -> Document:
        doc = await self.repo.get_by_id(doc_id)
        if doc:
            doc.status = "ready"
            doc.page_count = page_count
            doc.word_count = word_count
            doc.processed_at = datetime.now(timezone.utc)
            return await self.repo.update(doc)
        raise NotFoundError("Document")

    async def mark_failed(self, doc_id: uuid.UUID, error: str) -> Document:
        doc = await self.repo.get_by_id(doc_id)
        if doc:
            doc.status = "failed"
            doc.error_message = error
            return await self.repo.update(doc)
        raise NotFoundError("Document")
