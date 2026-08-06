# NeuraDesk — RAG Pipeline

## Pipeline Overview

```mermaid
graph TB
    subgraph Ingestion
        UP[Upload/URL] --> VAL[Validate]
        VAL --> PARSE[Parse]
        PARSE --> CLEAN[Clean]
        CLEAN --> CHUNK[Chunk]
        CHUNK --> EMBED[Embed]
        EMBED --> STORE[Store]
    end

    subgraph Retrieval
        QUERY[User Query] --> QEMBED[Embed Query]
        QEMBED --> SEARCH[Vector Search]
        SEARCH --> RERANK[Rerank]
        RERANK --> COMPRESS[Context Compression]
        COMPRESS --> PROMPT[Prompt Construction]
        PROMPT --> GENERATE[Grounded Generation]
        GENERATE --> CITE[Citation + Confidence]
    end
```

## Supported Formats

| Format | Parser | Library |
|--------|--------|---------|
| PDF | PyMuPDF (fitz) | pymupdf |
| DOCX | python-docx | python-docx |
| TXT | Direct read | built-in |
| Markdown | Direct read | built-in |
| CSV | pandas | pandas |
| PPTX | python-pptx | python-pptx |
| URL | BeautifulSoup + trafilatura | trafilatura |

## Ingestion Pipeline

### 1. Validation
```python
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".pptx"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
MIME_TYPE_MAP = {...}
```
- Check file extension and MIME type
- Verify file size limits
- Scan for malicious content (basic)
- Check user storage quota

### 2. Parsing
Each parser extracts:
- Plain text content
- Metadata (title, author, dates)
- Structural info (pages, headings, tables)
- Page/section boundaries for chunk attribution

### 3. Cleaning
- Remove excessive whitespace
- Strip headers/footers (PDF)
- Normalize unicode
- Remove boilerplate (URLs: nav, ads, cookie banners)
- Preserve semantic structure (headings, lists, tables)

### 4. Chunking
```python
CHUNK_CONFIG = {
    "chunk_size": 1000,       # tokens
    "chunk_overlap": 200,     # tokens
    "min_chunk_size": 100,    # tokens
    "separators": ["\n\n", "\n", ". ", " "],
}
```
Strategy: Recursive character text splitter with token counting (tiktoken)
- Respects paragraph boundaries
- Overlap ensures context continuity
- Metadata preserved: page_number, section_heading, document_id

### 5. Embedding
```python
EMBEDDING_CONFIG = {
    "model": "text-embedding-3-small",
    "dimensions": 1536,
    "batch_size": 100,
}
```
- Batch embed chunks for efficiency
- Store in pgvector with cosine similarity index

### 6. Storage
- Original file → Object storage (local/S3/R2)
- Chunks + embeddings → PostgreSQL
- Document metadata → PostgreSQL

## Retrieval Pipeline

### 1. Query Embedding
- Embed user query with same model
- Optional: HyDE (Hypothetical Document Embedding) for complex queries

### 2. Vector Search
```sql
SELECT dc.content, dc.metadata, ce.embedding <=> :query_embedding AS distance
FROM chunk_embeddings ce
JOIN document_chunks dc ON ce.chunk_id = dc.id
JOIN documents d ON dc.document_id = d.id
WHERE d.user_id = :user_id
  AND (:project_id IS NULL OR d.project_id = :project_id)
ORDER BY distance
LIMIT :top_k;
```

### 3. Reranking
- Score fusion: vector similarity + BM25 keyword match
- MMR (Maximal Marginal Relevance) for diversity
- Filter by minimum relevance threshold (0.7)

### 4. Context Compression
- Remove redundant chunks
- Truncate to fit token budget (4000 tokens for context)
- Preserve highest-scoring chunks
- Include chunk metadata for citation

### 5. Prompt Construction
```
System: You are NeuraDesk AI assistant. Answer based ONLY on the provided context.
If the context doesn't contain enough information, say so clearly.

Context:
[Chunk 1 - Document: {title}, Page: {page}]
{content}

[Chunk 2 - Document: {title}, Page: {page}]
{content}

User: {query}
```

### 6. Grounded Generation
- Generate response using context-enriched prompt
- Temperature: 0.3 for factual, 0.7 for creative
- Stream response via SSE

### 7. Citation & Confidence
- Map response segments to source chunks
- Calculate relevance scores per citation
- Compute overall confidence score
- Return structured response with citations array

## Background Processing

Document ingestion runs as FastAPI background task:
```
Upload → Return 202 Accepted → Background: Parse → Chunk → Embed → Update status
```
Frontend polls document status or receives webhook notification.

## Error Handling

| Stage | Error | Handling |
|-------|-------|----------|
| Validation | Invalid file type | 400 with message |
| Parsing | Corrupt file | Mark failed, notify user |
| Embedding | API rate limit | Retry with backoff |
| Storage | Quota exceeded | 413 with upgrade prompt |

## Performance Targets

| Metric | Target |
|--------|--------|
| Parse 10-page PDF | < 5s |
| Embed 100 chunks | < 10s |
| Vector search | < 200ms |
| End-to-end retrieval + generation | < 5s |
