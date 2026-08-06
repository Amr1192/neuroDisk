import uuid
from typing import Optional

from langchain_core.messages import AIMessage, HumanMessage
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agent.graph import NeuraDeskAgent
from app.core.exceptions import NotFoundError
from app.models.chat import Chat, Message, MessageCitation
from app.models.user_data import UsageRecord
from app.repositories.content import ChatRepository


class ChatService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ChatRepository(session)
        self.agent = NeuraDeskAgent(session)

    async def create_chat(
        self, user_id: uuid.UUID, title: str = "New Chat", project_id: Optional[uuid.UUID] = None
    ) -> Chat:
        chat = Chat(user_id=user_id, title=title, project_id=project_id)
        return await self.repo.create(chat)

    async def get_chat(self, chat_id: uuid.UUID, user_id: uuid.UUID) -> Chat:
        chat = await self.repo.get_with_messages(chat_id)
        if not chat or chat.user_id != user_id:
            raise NotFoundError("Chat")
        return chat

    async def list_chats(
        self, user_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> list[Chat]:
        return await self.repo.get_by_user(user_id, skip, limit)

    async def count_chats(self, user_id: uuid.UUID) -> int:
        return await self.repo.count_by_user(user_id)

    async def send_message(
        self, chat_id: uuid.UUID, user_id: uuid.UUID, content: str
    ) -> tuple[Message, Message]:
        chat = await self.get_chat(chat_id, user_id)

        user_message = Message(chat_id=chat_id, role="user", content=content)
        self.session.add(user_message)
        await self.session.flush()

        history = []
        for msg in chat.messages[-10:]:
            if msg.role == "user":
                history.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                history.append(AIMessage(content=msg.content))

        result = await self.agent.run(
            message=content,
            user_id=str(user_id),
            chat_id=str(chat_id),
            project_id=str(chat.project_id) if chat.project_id else None,
            history=history,
        )

        # Build citations up-front and pass them through the constructor so the
        # relationship collection is initialized eagerly (avoids an async
        # lazy-load when the response is serialized).
        citation_models = [
            MessageCitation(
                chunk_id=uuid.UUID(citation["chunk_id"]),
                document_id=uuid.UUID(citation["document_id"]),
                relevance_score=citation.get("relevance_score"),
                excerpt=citation.get("excerpt"),
            )
            for citation in result.get("citations", [])
        ]

        assistant_message = Message(
            chat_id=chat_id,
            role="assistant",
            content=result["content"],
            confidence_score=result.get("confidence_score"),
            metadata_={"intent": result.get("intent"), "plan": result.get("plan")},
            citations=citation_models,
        )
        self.session.add(assistant_message)
        await self.session.flush()

        if chat.title == "New Chat":
            chat.title = content[:80] + ("..." if len(content) > 80 else "")

        usage = UsageRecord(
            user_id=user_id,
            action="ai_chat",
            resource_type="chat",
            tokens_used=len(content.split()) + len(result["content"].split()),
        )
        self.session.add(usage)
        await self.session.flush()

        return user_message, assistant_message

    async def delete_chat(self, chat_id: uuid.UUID, user_id: uuid.UUID) -> None:
        chat = await self.get_chat(chat_id, user_id)
        await self.repo.delete(chat)
