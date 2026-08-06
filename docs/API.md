# NeuraDesk — API Design

Base URL: `/api/v1`

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register with email/password |
| POST | `/auth/login` | Login, returns JWT pair |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/logout` | Invalidate refresh token |
| POST | `/auth/forgot-password` | Send reset email |
| POST | `/auth/reset-password` | Reset with token |
| POST | `/auth/verify-email` | Verify email token |
| GET | `/auth/google` | Initiate Google OAuth |
| GET | `/auth/google/callback` | Google OAuth callback |
| GET | `/auth/github` | Initiate GitHub OAuth |
| GET | `/auth/github/callback` | GitHub OAuth callback |
| GET | `/auth/me` | Current user profile |

## Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get profile |
| PATCH | `/users/me` | Update profile |
| DELETE | `/users/me` | Delete account |
| POST | `/users/me/avatar` | Upload avatar |

## Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/projects` | List projects |
| POST | `/projects` | Create project |
| GET | `/projects/{id}` | Get project |
| PATCH | `/projects/{id}` | Update project |
| DELETE | `/projects/{id}` | Delete project |

## Collections

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/collections` | List collections |
| POST | `/collections` | Create collection |
| GET | `/collections/{id}` | Get collection |
| PATCH | `/collections/{id}` | Update collection |
| DELETE | `/collections/{id}` | Delete collection |
| POST | `/collections/{id}/documents` | Add documents |
| DELETE | `/collections/{id}/documents/{doc_id}` | Remove document |

## Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/documents` | List documents (paginated) |
| POST | `/documents/upload` | Upload file |
| POST | `/documents/url` | Import from URL |
| GET | `/documents/{id}` | Get document metadata |
| PATCH | `/documents/{id}` | Update metadata |
| DELETE | `/documents/{id}` | Delete document |
| GET | `/documents/{id}/download` | Download original |
| POST | `/documents/{id}/reprocess` | Re-run RAG pipeline |

## Chats

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/chats` | List chats |
| POST | `/chats` | Create chat |
| GET | `/chats/{id}` | Get chat with messages |
| PATCH | `/chats/{id}` | Update chat title |
| DELETE | `/chats/{id}` | Delete chat |
| POST | `/chats/{id}/messages` | Send message (triggers AI) |
| GET | `/chats/{id}/messages` | List messages |
| POST | `/chats/{id}/messages/stream` | Stream AI response (SSE) |

## AI

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/chat` | Direct AI chat (no persistence) |
| POST | `/ai/summarize` | Summarize document |
| POST | `/ai/extract-actions` | Extract action items |
| POST | `/ai/compare` | Compare documents |
| POST | `/ai/generate-report` | Generate report |
| POST | `/ai/explain` | Explain concept |

## Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/search` | Global search (docs, chats, prompts) |
| POST | `/search/semantic` | Semantic vector search |
| GET | `/search/conversations` | Search past conversations |

## Embeddings

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/embeddings/search` | Vector similarity search |
| GET | `/embeddings/stats` | Embedding statistics |

## Bookmarks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/bookmarks` | List bookmarks |
| POST | `/bookmarks` | Create bookmark |
| DELETE | `/bookmarks/{id}` | Delete bookmark |

## Saved Prompts

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/prompts` | List saved prompts |
| POST | `/prompts` | Create prompt |
| PATCH | `/prompts/{id}` | Update prompt |
| DELETE | `/prompts/{id}` | Delete prompt |

## Notifications

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/notifications` | List notifications |
| PATCH | `/notifications/{id}/read` | Mark as read |
| POST | `/notifications/read-all` | Mark all read |

## Settings

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/settings` | Get user settings |
| PATCH | `/settings` | Update settings |

## Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/overview` | Dashboard stats |
| GET | `/analytics/usage` | Usage over time |
| GET | `/analytics/documents` | Document analytics |
| GET | `/analytics/ai` | AI usage stats |

## History

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/history/activity` | Recent activity feed |
| GET | `/history/conversations` | Conversation history |

## Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/users` | List all users |
| PATCH | `/admin/users/{id}` | Update user (role, status) |
| DELETE | `/admin/users/{id}` | Deactivate user |
| GET | `/admin/analytics` | System analytics |
| GET | `/admin/health` | System health |
| GET | `/admin/logs` | Audit logs |
| GET | `/admin/usage` | AI usage across users |
| GET | `/admin/storage` | Storage usage |
| PATCH | `/admin/rate-limits/{user_id}` | Update rate limits |

## Uploads

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/uploads/presigned` | Get presigned upload URL |
| POST | `/uploads/complete` | Confirm upload completion |

## Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/health/ready` | Readiness probe |
| GET | `/health/live` | Liveness probe |

## Response Format

```json
{
  "success": true,
  "data": { },
  "message": "Optional message",
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 100
  }
}
```

## Error Format

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human readable message",
    "details": []
  }
}
```

## Authentication Header

```
Authorization: Bearer <access_token>
```

## Rate Limits

| Tier | Requests/min | AI calls/day |
|------|-------------|--------------|
| Free | 60 | 50 |
| Pro | 300 | 500 |
| Admin | Unlimited | Unlimited |
