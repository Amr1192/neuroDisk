import math
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.pipeline import RAGPipeline
from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas import (
    DocumentResponse,
    DocumentUpdate,
    PaginatedMeta,
    PaginatedResponse,
    ResponseBase,
    URLImportRequest,
)
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=PaginatedResponse[DocumentResponse])
async def list_documents(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    project_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    skip = (page - 1) * per_page
    docs = await service.list_documents(
        current_user.id, skip, per_page, project_id, status
    )
    total = await service.count_documents(current_user.id, project_id, status)
    return PaginatedResponse(
        data=[DocumentResponse.model_validate(d) for d in docs],
        meta=PaginatedMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=max(1, math.ceil(total / per_page)),
        ),
    )


@router.post("/upload", response_model=ResponseBase[DocumentResponse], status_code=201)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    project_id: Optional[uuid.UUID] = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    content = await file.read()
    service = DocumentService(db)
    doc = await service.upload(
        current_user.id,
        content,
        file.filename or "upload",
        len(content),
        project_id,
    )
    background_tasks.add_task(_process_document, doc.id)
    return ResponseBase(data=DocumentResponse.model_validate(doc))


@router.post("/url", response_model=ResponseBase[DocumentResponse], status_code=201)
async def import_url(
    body: URLImportRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    doc = await service.import_url(
        current_user.id, body.url, body.project_id, body.title
    )
    background_tasks.add_task(_process_document, doc.id)
    return ResponseBase(data=DocumentResponse.model_validate(doc))


@router.get("/{doc_id}", response_model=ResponseBase[DocumentResponse])
async def get_document(
    doc_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    doc = await service.get(doc_id, current_user.id)
    return ResponseBase(data=DocumentResponse.model_validate(doc))


@router.patch("/{doc_id}", response_model=ResponseBase[DocumentResponse])
async def update_document(
    doc_id: uuid.UUID,
    body: DocumentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    doc = await service.update(
        doc_id, current_user.id, **body.model_dump(exclude_unset=True)
    )
    return ResponseBase(data=DocumentResponse.model_validate(doc))


@router.delete("/{doc_id}", response_model=ResponseBase)
async def delete_document(
    doc_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    await service.delete(doc_id, current_user.id)
    return ResponseBase(message="Document deleted")


async def _process_document(doc_id: uuid.UUID):
    from app.core.database import async_session_factory

    async with async_session_factory() as session:
        pipeline = RAGPipeline(session)
        await pipeline.process_document(doc_id)
        await session.commit()
