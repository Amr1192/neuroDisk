# NeuraDesk — Database Design

## ER Diagram

```mermaid
erDiagram
    users ||--o{ sessions : has
    users ||--o{ projects : owns
    users ||--o{ documents : uploads
    users ||--o{ chats : creates
    users ||--o{ bookmarks : saves
    users ||--o{ saved_prompts : saves
    users ||--o{ notifications : receives
    users ||--o{ api_keys : generates
    users ||--o{ user_settings : has
    users }o--|| roles : has

    roles ||--o{ role_permissions : has
    permissions ||--o{ role_permissions : granted

    projects ||--o{ collections : contains
    projects ||--o{ documents : contains
    projects ||--o{ chats : contains

    collections ||--o{ collection_documents : includes
    documents ||--o{ collection_documents : belongs

    documents ||--o{ document_chunks : split_into
    document_chunks ||--o{ chunk_embeddings : has

    chats ||--o{ messages : contains
    messages ||--o{ message_citations : cites
    document_chunks ||--o{ message_citations : referenced

    users ||--o{ usage_records : tracks
    users ||--o{ audit_logs : generates
```

## Tables

### users
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NULL (OAuth users) |
| full_name | VARCHAR(255) | NOT NULL |
| avatar_url | TEXT | NULL |
| role_id | UUID | FK → roles |
| is_active | BOOLEAN | DEFAULT true |
| is_verified | BOOLEAN | DEFAULT false |
| oauth_provider | VARCHAR(50) | NULL |
| oauth_id | VARCHAR(255) | NULL |
| storage_used_bytes | BIGINT | DEFAULT 0 |
| storage_limit_bytes | BIGINT | DEFAULT 5368709120 |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### roles
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| name | VARCHAR(50) | UNIQUE (admin, user, viewer) |
| description | TEXT | |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### permissions
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| name | VARCHAR(100) | UNIQUE |
| resource | VARCHAR(50) | |
| action | VARCHAR(50) | |

### role_permissions
| Column | Type | Constraints |
|--------|------|-------------|
| role_id | UUID | FK → roles, PK |
| permission_id | UUID | FK → permissions, PK |

### sessions
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| refresh_token_hash | VARCHAR(255) | NOT NULL |
| user_agent | TEXT | |
| ip_address | INET | |
| expires_at | TIMESTAMPTZ | NOT NULL |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### email_verifications
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| token_hash | VARCHAR(255) | NOT NULL |
| expires_at | TIMESTAMPTZ | NOT NULL |
| used_at | TIMESTAMPTZ | NULL |

### password_resets
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| token_hash | VARCHAR(255) | NOT NULL |
| expires_at | TIMESTAMPTZ | NOT NULL |
| used_at | TIMESTAMPTZ | NULL |

### projects
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| name | VARCHAR(255) | NOT NULL |
| description | TEXT | |
| color | VARCHAR(7) | DEFAULT '#4F46E5' |
| icon | VARCHAR(50) | DEFAULT 'folder' |
| is_archived | BOOLEAN | DEFAULT false |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### collections
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects |
| user_id | UUID | FK → users |
| name | VARCHAR(255) | NOT NULL |
| description | TEXT | |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### documents
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| project_id | UUID | FK → projects, NULL |
| title | VARCHAR(500) | NOT NULL |
| filename | VARCHAR(500) | NOT NULL |
| file_type | VARCHAR(50) | NOT NULL |
| mime_type | VARCHAR(100) | NOT NULL |
| file_size_bytes | BIGINT | NOT NULL |
| storage_path | TEXT | NOT NULL |
| source_url | TEXT | NULL |
| status | VARCHAR(50) | pending/processing/ready/failed |
| page_count | INTEGER | NULL |
| word_count | INTEGER | NULL |
| metadata | JSONB | DEFAULT '{}' |
| error_message | TEXT | NULL |
| processed_at | TIMESTAMPTZ | NULL |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### collection_documents
| Column | Type | Constraints |
|--------|------|-------------|
| collection_id | UUID | FK → collections, PK |
| document_id | UUID | FK → documents, PK |

### document_chunks
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| document_id | UUID | FK → documents |
| chunk_index | INTEGER | NOT NULL |
| content | TEXT | NOT NULL |
| token_count | INTEGER | |
| page_number | INTEGER | NULL |
| metadata | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### chunk_embeddings
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| chunk_id | UUID | FK → document_chunks, UNIQUE |
| embedding | vector(1536) | NOT NULL |
| model | VARCHAR(100) | DEFAULT 'text-embedding-3-small' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### chats
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| project_id | UUID | FK → projects, NULL |
| title | VARCHAR(500) | DEFAULT 'New Chat' |
| is_archived | BOOLEAN | DEFAULT false |
| metadata | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### messages
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| chat_id | UUID | FK → chats |
| role | VARCHAR(20) | user/assistant/system/tool |
| content | TEXT | NOT NULL |
| confidence_score | FLOAT | NULL |
| tool_calls | JSONB | NULL |
| metadata | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### message_citations
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| message_id | UUID | FK → messages |
| chunk_id | UUID | FK → document_chunks |
| document_id | UUID | FK → documents |
| relevance_score | FLOAT | |
| excerpt | TEXT | |

### bookmarks
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| resource_type | VARCHAR(50) | document/chat/message |
| resource_id | UUID | NOT NULL |
| title | VARCHAR(500) | |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### saved_prompts
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| title | VARCHAR(255) | NOT NULL |
| content | TEXT | NOT NULL |
| category | VARCHAR(100) | |
| is_public | BOOLEAN | DEFAULT false |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### notifications
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| type | VARCHAR(50) | NOT NULL |
| title | VARCHAR(255) | NOT NULL |
| message | TEXT | |
| is_read | BOOLEAN | DEFAULT false |
| metadata | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### user_settings
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users, UNIQUE |
| theme | VARCHAR(20) | DEFAULT 'dark' |
| language | VARCHAR(10) | DEFAULT 'en' |
| email_notifications | BOOLEAN | DEFAULT true |
| ai_model | VARCHAR(100) | DEFAULT 'gpt-4o' |
| preferences | JSONB | DEFAULT '{}' |
| updated_at | TIMESTAMPTZ | DEFAULT now() |

### api_keys
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| name | VARCHAR(255) | NOT NULL |
| key_hash | VARCHAR(255) | NOT NULL |
| key_prefix | VARCHAR(10) | NOT NULL |
| last_used_at | TIMESTAMPTZ | NULL |
| expires_at | TIMESTAMPTZ | NULL |
| is_active | BOOLEAN | DEFAULT true |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### usage_records
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| action | VARCHAR(100) | NOT NULL |
| resource_type | VARCHAR(50) | |
| tokens_used | INTEGER | DEFAULT 0 |
| cost_usd | DECIMAL(10,6) | DEFAULT 0 |
| metadata | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### audit_logs
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users, NULL |
| action | VARCHAR(100) | NOT NULL |
| resource_type | VARCHAR(50) | |
| resource_id | UUID | NULL |
| ip_address | INET | |
| user_agent | TEXT | |
| details | JSONB | DEFAULT '{}' |
| created_at | TIMESTAMPTZ | DEFAULT now() |

### rate_limits
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| endpoint | VARCHAR(255) | NOT NULL |
| requests_count | INTEGER | DEFAULT 0 |
| window_start | TIMESTAMPTZ | NOT NULL |

## Indexes

```sql
CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_document_chunks_document_id ON document_chunks(document_id);
CREATE INDEX idx_chunk_embeddings_vector ON chunk_embeddings USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_messages_chat_id ON messages(chat_id);
CREATE INDEX idx_chats_user_id ON chats(user_id);
CREATE INDEX idx_usage_records_user_id_created ON usage_records(user_id, created_at);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read);
```
