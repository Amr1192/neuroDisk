import math
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas import (
    ChatCreate,
    ChatResponse,
    CitationResponse,
    MessageResponse,
    PaginatedMeta,
    PaginatedResponse,
    ResponseBase,
    SendMessageRequest,
)
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chats", tags=["Chats"])


def _message_to_response(msg) -> MessageResponse:
    citations = [
        CitationResponse(
            document_id=c.document_id,
            chunk_id=c.chunk_id,
            relevance_score=c.relevance_score,
            excerpt=c.excerpt,
        )
        for c in (msg.citations or [])
    ]
    return MessageResponse(
        id=msg.id,
        role=msg.role,
        content=msg.content,
        confidence_score=msg.confidence_score,
        citations=citations,
        created_at=msg.created_at,
    )


@router.get("", response_model=PaginatedResponse[ChatResponse])
async def list_chats(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)
    skip = (page - 1) * per_page
    chats = await service.list_chats(current_user.id, skip, per_page)
    total = await service.count_chats(current_user.id)
    return PaginatedResponse(
        data=[
            ChatResponse(
                id=c.id,
                title=c.title,
                project_id=c.project_id,
                is_archived=c.is_archived,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in chats
        ],
        meta=PaginatedMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=max(1, math.ceil(total / per_page)),
        ),
    )


@router.post("", response_model=ResponseBase[ChatResponse], status_code=201)
async def create_chat(
    body: ChatCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)
    chat = await service.create_chat(current_user.id, body.title, body.project_id)
    return ResponseBase(
        data=ChatResponse(
            id=chat.id,
            title=chat.title,
            project_id=chat.project_id,
            is_archived=chat.is_archived,
            created_at=chat.created_at,
            updated_at=chat.updated_at,
            messages=[],
        )
    )


@router.get("/{chat_id}", response_model=ResponseBase[ChatResponse])
async def get_chat(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)
    chat = await service.get_chat(chat_id, current_user.id)
    return ResponseBase(
        data=ChatResponse(
            id=chat.id,
            title=chat.title,
            project_id=chat.project_id,
            is_archived=chat.is_archived,
            created_at=chat.created_at,
            updated_at=chat.updated_at,
            messages=[_message_to_response(m) for m in chat.messages],
        )
    )


@router.post("/{chat_id}/messages", response_model=ResponseBase[MessageResponse])
async def send_message(
    chat_id: uuid.UUID,
    body: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)
    _, assistant_msg = await service.send_message(chat_id, current_user.id, body.content)
    return ResponseBase(data=_message_to_response(assistant_msg))


@router.delete("/{chat_id}", response_model=ResponseBase)
async def delete_chat(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)
    await service.delete_chat(chat_id, current_user.id)
    return ResponseBase(message="Chat deleted")
