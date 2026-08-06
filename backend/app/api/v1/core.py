import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.database import get_db
from app.dependencies import get_admin_user, get_current_user
from app.models.chat import Chat
from app.models.document import Document
from app.models.project import Project
from app.models.user import User
from app.models.user_data import AuditLog, Bookmark, Notification, UsageRecord, UserSettings
from app.repositories.content import ProjectRepository
from app.schemas import (
    AdminAnalytics,
    AdminUserResponse,
    AnalyticsOverview,
    BookmarkCreate,
    BookmarkResponse,
    NotificationResponse,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
    ResponseBase,
    SearchRequest,
    SearchResult,
    UserSettingsResponse,
    UserSettingsUpdate,
    UserUpdateRequest,
)

settings = get_settings()


def _start_of_today_utc() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


async def _count_ai_calls(db: AsyncSession, user_id: uuid.UUID | None, since: datetime | None) -> int:
    stmt = select(func.count()).select_from(UsageRecord).where(
        UsageRecord.action.like("ai_%")
    )
    if user_id is not None:
        stmt = stmt.where(UsageRecord.user_id == user_id)
    if since is not None:
        stmt = stmt.where(UsageRecord.created_at >= since)
    return await db.scalar(stmt) or 0

router = APIRouter(tags=["Core"])


# --- Users ---
users_router = APIRouter(prefix="/users", tags=["Users"])


@users_router.get("/me", response_model=ResponseBase)
async def get_profile(current_user: User = Depends(get_current_user)):
    from app.schemas import UserResponse
    return ResponseBase(data=UserResponse.model_validate(current_user))


@users_router.patch("/me", response_model=ResponseBase)
async def update_profile(
    body: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.schemas import UserResponse
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    await db.flush()
    return ResponseBase(data=UserResponse.model_validate(current_user))


# --- Projects ---
projects_router = APIRouter(prefix="/projects", tags=["Projects"])


@projects_router.get("", response_model=ResponseBase[list[ProjectResponse]])
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ProjectRepository(db)
    projects = await repo.get_by_user(current_user.id)
    return ResponseBase(data=[ProjectResponse.model_validate(p) for p in projects])


@projects_router.post("", response_model=ResponseBase[ProjectResponse], status_code=201)
async def create_project(
    body: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = Project(user_id=current_user.id, **body.model_dump())
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return ResponseBase(data=ProjectResponse.model_validate(project))


@projects_router.patch("/{project_id}", response_model=ResponseBase[ProjectResponse])
async def update_project(
    project_id: uuid.UUID,
    body: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Project")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    await db.flush()
    return ResponseBase(data=ProjectResponse.model_validate(project))


@projects_router.delete("/{project_id}", response_model=ResponseBase)
async def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Project")
    await db.delete(project)
    return ResponseBase(message="Project deleted")


# --- Search ---
search_router = APIRouter(prefix="/search", tags=["Search"])


@search_router.post("/semantic", response_model=ResponseBase[list[SearchResult]])
async def semantic_search(
    body: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.ai.rag.pipeline import RAGPipeline

    pipeline = RAGPipeline(db)
    chunks = await pipeline.search(
        body.query, current_user.id, body.project_id, body.top_k
    )
    return ResponseBase(
        data=[
            SearchResult(
                chunk_id=c.chunk_id,
                document_id=c.document_id,
                document_title=c.document_title,
                content=c.content[:500],
                relevance_score=c.relevance_score,
                page_number=c.page_number,
            )
            for c in chunks
        ]
    )


# --- Analytics ---
analytics_router = APIRouter(prefix="/analytics", tags=["Analytics"])


@analytics_router.get("/overview", response_model=ResponseBase[AnalyticsOverview])
async def analytics_overview(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_count = await db.scalar(
        select(func.count()).select_from(Document).where(Document.user_id == current_user.id)
    )
    chat_count = await db.scalar(
        select(func.count()).select_from(Chat).where(Chat.user_id == current_user.id)
    )
    project_count = await db.scalar(
        select(func.count()).select_from(Project).where(Project.user_id == current_user.id)
    )
    ai_calls_today = await _count_ai_calls(db, current_user.id, _start_of_today_utc())
    return ResponseBase(
        data=AnalyticsOverview(
            total_documents=doc_count or 0,
            total_chats=chat_count or 0,
            total_projects=project_count or 0,
            storage_used_bytes=current_user.storage_used_bytes,
            ai_calls_today=ai_calls_today,
            ai_calls_limit=settings.AI_DAILY_LIMIT,
        )
    )


# --- Settings ---
settings_router = APIRouter(prefix="/settings", tags=["Settings"])


@settings_router.get("", response_model=ResponseBase[UserSettingsResponse])
async def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(UserSettings).where(UserSettings.user_id == current_user.id)
    result = await db.execute(stmt)
    user_settings = result.scalar_one_or_none()
    if not user_settings:
        user_settings = UserSettings(user_id=current_user.id)
        db.add(user_settings)
        await db.flush()
    return ResponseBase(data=UserSettingsResponse.model_validate(user_settings))


@settings_router.patch("", response_model=ResponseBase[UserSettingsResponse])
async def update_user_settings(
    body: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(UserSettings).where(UserSettings.user_id == current_user.id)
    result = await db.execute(stmt)
    user_settings = result.scalar_one_or_none()
    if not user_settings:
        user_settings = UserSettings(user_id=current_user.id)
        db.add(user_settings)
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(user_settings, key, value)
    await db.flush()
    return ResponseBase(data=UserSettingsResponse.model_validate(user_settings))


# --- Notifications ---
notifications_router = APIRouter(prefix="/notifications", tags=["Notifications"])


@notifications_router.get("", response_model=ResponseBase[list[NotificationResponse]])
async def list_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
    )
    result = await db.execute(stmt)
    notifications = result.scalars().all()
    return ResponseBase(
        data=[NotificationResponse.model_validate(n) for n in notifications]
    )


@notifications_router.post("/read-all", response_model=ResponseBase)
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import update

    await db.execute(
        update(Notification)
        .where(Notification.user_id == current_user.id, Notification.is_read == False)  # noqa: E712
        .values(is_read=True)
    )
    return ResponseBase(message="All notifications marked as read")


@notifications_router.post("/{notification_id}/read", response_model=ResponseBase)
async def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    notification = await db.get(Notification, notification_id)
    if not notification or notification.user_id != current_user.id:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Notification")
    notification.is_read = True
    await db.flush()
    return ResponseBase(message="Notification marked as read")


# --- Bookmarks ---
bookmarks_router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@bookmarks_router.get("", response_model=ResponseBase[list[BookmarkResponse]])
async def list_bookmarks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Bookmark)
        .where(Bookmark.user_id == current_user.id)
        .order_by(Bookmark.created_at.desc())
    )
    result = await db.execute(stmt)
    bookmarks = result.scalars().all()
    return ResponseBase(data=[BookmarkResponse.model_validate(b) for b in bookmarks])


@bookmarks_router.post("", response_model=ResponseBase[BookmarkResponse], status_code=201)
async def create_bookmark(
    body: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Avoid duplicate bookmarks for the same resource.
    existing = await db.execute(
        select(Bookmark).where(
            Bookmark.user_id == current_user.id,
            Bookmark.resource_type == body.resource_type,
            Bookmark.resource_id == body.resource_id,
        )
    )
    bookmark = existing.scalar_one_or_none()
    if bookmark is None:
        bookmark = Bookmark(
            user_id=current_user.id,
            resource_type=body.resource_type,
            resource_id=body.resource_id,
            title=body.title,
        )
        db.add(bookmark)
        await db.flush()
        await db.refresh(bookmark)
    return ResponseBase(data=BookmarkResponse.model_validate(bookmark))


@bookmarks_router.delete("/{bookmark_id}", response_model=ResponseBase)
async def delete_bookmark(
    bookmark_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bookmark = await db.get(Bookmark, bookmark_id)
    if not bookmark or bookmark.user_id != current_user.id:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Bookmark")
    await db.delete(bookmark)
    return ResponseBase(message="Bookmark deleted")


# --- Admin ---
admin_router = APIRouter(prefix="/admin", tags=["Admin"])


@admin_router.get("/users", response_model=ResponseBase[list[AdminUserResponse]])
async def admin_list_users(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy.orm import selectinload

    stmt = select(User).options(selectinload(User.role)).limit(100)
    result = await db.execute(stmt)
    users = result.scalars().all()
    return ResponseBase(data=[AdminUserResponse.model_validate(u) for u in users])


@admin_router.get("/analytics", response_model=ResponseBase[AdminAnalytics])
async def admin_analytics(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    total_users = await db.scalar(select(func.count()).select_from(User))
    active_users = await db.scalar(
        select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
    )
    total_docs = await db.scalar(select(func.count()).select_from(Document))
    total_storage = await db.scalar(select(func.coalesce(func.sum(User.storage_used_bytes), 0)))
    ai_calls_today = await _count_ai_calls(db, None, _start_of_today_utc())
    ai_calls_total = await _count_ai_calls(db, None, None)
    return ResponseBase(
        data=AdminAnalytics(
            total_users=total_users or 0,
            active_users=active_users or 0,
            total_documents=total_docs or 0,
            total_storage_bytes=int(total_storage or 0),
            ai_calls_today=ai_calls_today,
            ai_calls_total=ai_calls_total,
        )
    )


@admin_router.get("/logs", response_model=ResponseBase)
async def admin_logs(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100)
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return ResponseBase(
        data=[
            {
                "id": str(log.id),
                "action": log.action,
                "resource_type": log.resource_type,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]
    )
