# NeuraDesk — System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph Client
        FE[Next.js 15 Frontend]
    end

    subgraph Gateway
        NG[Nginx Reverse Proxy]
    end

    subgraph Backend
        API[FastAPI Application]
        BG[Background Workers]
        AI[LangGraph AI Agent]
        RAG[RAG Pipeline]
    end

    subgraph Data
        PG[(PostgreSQL + pgvector)]
        FS[Local/S3/R2 Storage]
        REDIS[(Redis Cache)]
    end

    subgraph External
        OAI[OpenAI API]
        GOOGLE[Google OAuth]
        GITHUB[GitHub OAuth]
        SMTP[Email Service]
    end

    FE --> NG
    NG --> API
    API --> PG
    API --> FS
    API --> REDIS
    API --> AI
    AI --> RAG
    RAG --> PG
    RAG --> OAI
    AI --> OAI
    API --> GOOGLE
    API --> GITHUB
    API --> SMTP
    BG --> RAG
    BG --> PG
```

## Layer Architecture (Backend)

```
┌─────────────────────────────────────────────┐
│              API Layer (Routes)              │
├─────────────────────────────────────────────┤
│           Middleware (Auth, CORS,            │
│           Rate Limit, Logging)               │
├─────────────────────────────────────────────┤
│              Service Layer                   │
│  (Business Logic, Orchestration)            │
├─────────────────────────────────────────────┤
│           Repository Layer                   │
│  (Data Access, Query Abstraction)           │
├─────────────────────────────────────────────┤
│              Model Layer                     │
│  (SQLAlchemy ORM, Pydantic Schemas)         │
├─────────────────────────────────────────────┤
│         Infrastructure Layer                 │
│  (Storage, Email, AI, Cache)                │
└─────────────────────────────────────────────┘
```

## Frontend Architecture

```
┌─────────────────────────────────────────────┐
│              App Router Pages                │
├─────────────────────────────────────────────┤
│         Feature Components                   │
│  (Chat, Documents, Projects, Admin)         │
├─────────────────────────────────────────────┤
│         Shared UI (shadcn/ui)               │
├─────────────────────────────────────────────┤
│    State: Zustand + TanStack Query          │
├─────────────────────────────────────────────┤
│    API Client (Axios) + Types (Zod)       │
└─────────────────────────────────────────────┘
```

## Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as FastAPI
    participant DB as PostgreSQL
    participant OAuth as OAuth Provider

    U->>FE: Login (email/OAuth)
    FE->>API: POST /auth/login
    alt OAuth
        API->>OAuth: Exchange code
        OAuth->>API: User profile
    end
    API->>DB: Validate/Create user
    API->>FE: Access + Refresh tokens
    FE->>FE: Store tokens (httpOnly cookie)
    
    Note over FE,API: Subsequent requests
    FE->>API: Request + Bearer token
    API->>API: Validate JWT
    API->>FE: Response
    
    Note over FE,API: Token refresh
    FE->>API: POST /auth/refresh
    API->>FE: New access token
```

## RAG Pipeline Flow

```mermaid
graph LR
    A[Upload] --> B[Validate]
    B --> C[Parse]
    C --> D[Clean]
    D --> E[Chunk]
    E --> F[Embed]
    F --> G[Store Vectors]
    
    H[Query] --> I[Embed Query]
    I --> J[Semantic Search]
    J --> K[Context Compression]
    K --> L[Prompt Construction]
    L --> M[Grounded Generation]
    M --> N[Citation + Confidence]
```

## AI Agent Architecture

```mermaid
graph TB
    START([User Message]) --> PLAN[Planner Node]
    PLAN --> ROUTE{Route Decision}
    ROUTE -->|Need docs| RETRIEVE[Retrieval Tool]
    ROUTE -->|Need search| SEARCH[Conversation Search]
    ROUTE -->|Need action| ACTION[Action Tools]
    ROUTE -->|Sufficient context| GENERATE[Generate Response]
    RETRIEVE --> REFLECT[Reflection Node]
    SEARCH --> REFLECT
    ACTION --> REFLECT
    REFLECT -->|Need more| PLAN
    REFLECT -->|Ready| GENERATE
    GENERATE --> END([Response + Citations])
```

## Storage Abstraction

```python
# Protocol-based storage — swap Local ↔ S3 ↔ R2 without changing business logic
StorageBackend (Protocol)
├── LocalStorageBackend    # Development
├── S3StorageBackend       # Production AWS
└── R2StorageBackend       # Production Cloudflare
```

## Deployment Architecture

```mermaid
graph TB
    subgraph Docker Compose
        NG[Nginx :80/443]
        FE_C[Frontend Container]
        BE_C[Backend Container]
        PG_C[PostgreSQL + pgvector]
        RD_C[Redis]
    end
    
    NG --> FE_C
    NG --> BE_C
    BE_C --> PG_C
    BE_C --> RD_C
```

## Security Layers

1. **Network** — Nginx TLS termination, CORS whitelist
2. **Authentication** — JWT + refresh rotation, OAuth 2.0
3. **Authorization** — RBAC middleware, resource ownership checks
4. **Input** — Pydantic validation, file type/size limits
5. **Data** — Parameterized queries (SQLAlchemy), XSS sanitization
6. **Rate Limiting** — Per-user/IP token bucket (Redis-backed)
7. **Audit** — All admin actions and auth events logged

## Technology Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Vector DB | pgvector | Single DB, ACID, no extra infra |
| Agent Framework | LangGraph | Stateful multi-step agents |
| ORM | SQLAlchemy 2.0 async | Production-grade, migrations |
| State Management | Zustand + TanStack Query | Lightweight + server cache |
| File Storage | Protocol abstraction | Cloud-agnostic |
