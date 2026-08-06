import uuid
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.document import Document, DocumentChunk
from app.models.project import Collection, Project
from app.models.chat import Chat, Message
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Document)

    async def get_by_user(
        self,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
        project_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
    ) -> list[Document]:
        stmt = select(Document).where(Document.user_id == user_id)
        if project_id:
            stmt = stmt.where(Document.project_id == project_id)
        if status:
            stmt = stmt.where(Document.status == status)
        stmt = stmt.order_by(Document.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_with_chunks(self, doc_id: uuid.UUID) -> Optional[Document]:
        stmt = (
            select(Document)
            .options(selectinload(Document.chunks))
            .where(Document.id == doc_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def count_by_user(
        self,
        user_id: uuid.UUID,
        project_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
    ) -> int:
        stmt = select(func.count()).select_from(Document).where(Document.user_id == user_id)
        if project_id:
            stmt = stmt.where(Document.project_id == project_id)
        if status:
            stmt = stmt.where(Document.status == status)
        result = await self.session.execute(stmt)
        return result.scalar_one()


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Project)

    async def get_by_user(
        self, user_id: uuid.UUID, skip: int = 0, limit: int = 20, include_archived: bool = False
    ) -> list[Project]:
        stmt = select(Project).where(Project.user_id == user_id)
        if not include_archived:
            stmt = stmt.where(Project.is_archived == False)  # noqa: E712
        stmt = stmt.order_by(Project.updated_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class ChatRepository(BaseRepository[Chat]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Chat)

    async def get_by_user(
        self, user_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> list[Chat]:
        stmt = (
            select(Chat)
            .where(Chat.user_id == user_id, Chat.is_archived == False)  # noqa: E712
            .order_by(Chat.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: uuid.UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(Chat)
            .where(Chat.user_id == user_id, Chat.is_archived == False)  # noqa: E712
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_with_messages(self, chat_id: uuid.UUID) -> Optional[Chat]:
        stmt = (
            select(Chat)
            .options(
                selectinload(Chat.messages).selectinload(Message.citations)
            )
            .where(Chat.id == chat_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search_messages(
        self, user_id: uuid.UUID, query: str, limit: int = 10
    ) -> list[Message]:
        stmt = (
            select(Message)
            .join(Chat)
            .where(Chat.user_id == user_id)
            .where(Message.content.ilike(f"%{query}%"))
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
