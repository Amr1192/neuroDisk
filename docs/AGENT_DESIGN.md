# NeuraDesk — AI Agent Design

## Agent Overview

NeuraDesk uses a **LangGraph state machine** agent that orchestrates multi-step reasoning, tool selection, retrieval, and response generation.

## Agent State

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_id: str
    chat_id: str
    project_id: Optional[str]
    plan: Optional[str]
    retrieved_chunks: list[RetrievedChunk]
    tool_results: list[ToolResult]
    needs_retrieval: bool
    needs_clarification: bool
    confidence_score: float
    citations: list[Citation]
    iteration_count: int
    max_iterations: int
```

## Graph Nodes

```mermaid
graph TB
    START([Entry]) --> ANALYZE[analyze_intent]
    ANALYZE --> PLAN[create_plan]
    PLAN --> ROUTE{route_decision}
    
    ROUTE -->|retrieve| RETRIEVE[document_retrieval]
    ROUTE -->|search_history| HISTORY[conversation_search]
    ROUTE -->|summarize| SUMMARIZE[summarize_tool]
    ROUTE -->|extract| EXTRACT[extract_actions_tool]
    ROUTE -->|compare| COMPARE[compare_docs_tool]
    ROUTE -->|report| REPORT[generate_report_tool]
    ROUTE -->|clarify| CLARIFY[ask_clarification]
    ROUTE -->|direct| GENERATE[generate_response]
    
    RETRIEVE --> REFLECT[reflect_on_results]
    HISTORY --> REFLECT
    SUMMARIZE --> REFLECT
    EXTRACT --> REFLECT
    COMPARE --> REFLECT
    REPORT --> REFLECT
    
    REFLECT --> DECIDE{sufficient?}
    DECIDE -->|no, retry| PLAN
    DECIDE -->|need clarification| CLARIFY
    DECIDE -->|yes| GENERATE
    
    CLARIFY --> END_NODE([Return question])
    GENERATE --> END_NODE
```

## Node Descriptions

### 1. analyze_intent
- Classifies user message intent using structured output
- Categories: question, summarize, compare, extract, report, explain, plan, search, general
- Determines if retrieval is needed

### 2. create_plan
- Generates step-by-step plan for complex queries
- Uses GPT with structured output (Pydantic model)
- Plan includes: steps, tools needed, expected outputs

### 3. route_decision
- Conditional edge based on intent + plan
- Routes to appropriate tool node or direct generation

### 4. document_retrieval
- Embeds query → semantic search → rerank → compress context
- Filters by project/collection if scoped
- Returns top-k chunks with relevance scores

### 5. conversation_search
- Searches previous chat messages for relevant context
- Uses embedding similarity on message history

### 6. Tool Nodes
- **summarize_tool**: Summarize specific document(s)
- **extract_actions_tool**: Extract action items with assignees/dates
- **compare_docs_tool**: Side-by-side document comparison
- **generate_report_tool**: Structured report generation

### 7. reflect_on_results
- Agent evaluates if retrieved context is sufficient
- Checks: relevance, completeness, contradictions
- Decides: proceed, retry with different query, or ask clarification

### 8. ask_clarification
- Generates targeted follow-up question
- Triggered when context is ambiguous or insufficient

### 9. generate_response
- Constructs final prompt with compressed context
- Generates grounded response with citations
- Computes confidence score

## Tools

| Tool | Description | Input | Output |
|------|-------------|-------|--------|
| `search_documents` | Semantic search across documents | query, filters | chunks[] |
| `search_conversations` | Search chat history | query | messages[] |
| `summarize_document` | Summarize a document | document_id | summary |
| `extract_action_items` | Extract tasks from doc | document_id | actions[] |
| `compare_documents` | Compare two documents | doc_id_1, doc_id_2 | comparison |
| `generate_report` | Generate structured report | topic, doc_ids[] | report |
| `get_document_metadata` | Get doc info | document_id | metadata |

## Confidence Scoring

```python
confidence = weighted_average([
    retrieval_relevance_score,    # 0.4 weight
    context_coverage_score,       # 0.3 weight
    source_agreement_score,       # 0.2 weight
    model_logprob_score,          # 0.1 weight
])
```

| Score | Label | UI Treatment |
|-------|-------|--------------|
| 0.8-1.0 | High | Green badge |
| 0.5-0.79 | Medium | Yellow badge |
| 0.0-0.49 | Low | Red badge + disclaimer |

## Anti-Hallucination Strategy

1. **Retrieval-first**: Agent must attempt retrieval before answering factual questions
2. **Citation requirement**: Responses referencing documents must include citations
3. **Confidence threshold**: Below 0.5, prepend disclaimer
4. **Reflection loop**: Agent validates its own answer against retrieved context
5. **Structured outputs**: Use Pydantic models for factual extractions
6. **System prompt guardrails**: Explicit instructions to say "I don't have enough information" when context is insufficient

## Memory

- **Short-term**: Current conversation messages (within chat)
- **Long-term**: Conversation search tool queries past chats
- **Working memory**: Agent state persists across nodes within a single request

## Model Configuration

```python
AGENT_CONFIG = {
    "planning_model": "gpt-4o",
    "generation_model": "gpt-4o",
    "embedding_model": "text-embedding-3-small",
    "temperature": 0.3,
    "max_tokens": 4096,
    "max_iterations": 5,
    "retrieval_top_k": 10,
    "rerank_top_k": 5,
}
```
