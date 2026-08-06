from datetime import datetime
from typing import Any, Generic, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

T = TypeVar("T")


class ResponseBase(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    message: Optional[str] = None


class PaginatedMeta(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    data: list[T]
    meta: PaginatedMeta


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[Any] = []


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: Optional[str] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: str
    full_name: str
    avatar_url: Optional[str] = None
    role: RoleResponse
    is_active: bool
    is_verified: bool
    storage_used_bytes: int
    storage_limit_bytes: int
    created_at: datetime


class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    avatar_url: Optional[str] = None


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    color: str = "#4F46E5"
    icon: str = "folder"


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    is_archived: Optional[bool] = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: Optional[str] = None
    color: str
    icon: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class CollectionCreate(BaseModel):
    project_id: UUID
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None


class CollectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    name: str
    description: Optional[str] = None
    created_at: datetime


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    filename: str
    file_type: str
    mime_type: str
    file_size_bytes: int
    status: str
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    project_id: Optional[UUID] = None
    source_url: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    project_id: Optional[UUID] = None


class URLImportRequest(BaseModel):
    url: str = Field(min_length=1)
    project_id: Optional[UUID] = None
    title: Optional[str] = None


class ChatCreate(BaseModel):
    title: str = "New Chat"
    project_id: Optional[UUID] = None


class ChatUpdate(BaseModel):
    title: Optional[str] = None
    is_archived: Optional[bool] = None


class CitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    document_id: UUID
    chunk_id: UUID
    relevance_score: Optional[float] = None
    excerpt: Optional[str] = None
    document_title: Optional[str] = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    role: str
    content: str
    confidence_score: Optional[float] = None
    citations: list[CitationResponse] = []
    created_at: datetime


class ChatResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    project_id: Optional[UUID] = None
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    messages: list[MessageResponse] = []


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=32000)
    document_ids: Optional[list[UUID]] = None


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    project_id: Optional[UUID] = None
    top_k: int = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    document_title: str
    content: str
    relevance_score: float
    page_number: Optional[int] = None


class BookmarkCreate(BaseModel):
    resource_type: str
    resource_id: UUID
    title: str


class BookmarkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    resource_type: str
    resource_id: UUID
    title: str
    created_at: datetime


class SavedPromptCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    category: Optional[str] = None


class SavedPromptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    content: str
    category: Optional[str] = None
    created_at: datetime


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    type: str
    title: str
    message: Optional[str] = None
    is_read: bool
    created_at: datetime


class UserSettingsUpdate(BaseModel):
    theme: Optional[str] = None
    language: Optional[str] = None
    email_notifications: Optional[bool] = None
    ai_model: Optional[str] = None


class UserSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    theme: str
    language: str
    email_notifications: bool
    ai_model: str
    preferences: dict[str, Any] = {}


class AnalyticsOverview(BaseModel):
    total_documents: int
    total_chats: int
    total_projects: int
    storage_used_bytes: int
    ai_calls_today: int
    ai_calls_limit: int


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: str
    full_name: str
    role: RoleResponse
    is_active: bool
    is_verified: bool
    storage_used_bytes: int
    created_at: datetime


class AdminAnalytics(BaseModel):
    total_users: int
    active_users: int
    total_documents: int
    total_storage_bytes: int
    ai_calls_today: int
    ai_calls_total: int


class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    redis: str


class AISummarizeRequest(BaseModel):
    document_id: UUID


class AICompareRequest(BaseModel):
    document_id_1: UUID
    document_id_2: UUID


class AIReportRequest(BaseModel):
    topic: str
    document_ids: list[UUID]
    project_id: Optional[UUID] = None


class AIExplainRequest(BaseModel):
    concept: str
    document_ids: Optional[list[UUID]] = None
