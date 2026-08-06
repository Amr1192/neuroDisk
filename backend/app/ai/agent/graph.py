from typing import Annotated, Literal, Optional, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.pipeline import RAGPipeline, RetrievedChunk
from app.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)

SYSTEM_PROMPT = """You are NeuraDesk AI, an intelligent research assistant.
Answer questions based ONLY on the provided context when available.
Always cite your sources when referencing documents.
If you don't have enough information, clearly say so — never hallucinate.
Be concise, accurate, and helpful."""


class IntentAnalysis(BaseModel):
    intent: Literal[
        "question", "summarize", "compare", "extract", "report", "explain", "plan", "search", "general"
    ] = Field(description="Primary intent of the user message")
    needs_retrieval: bool = Field(description="Whether document retrieval is needed")
    reasoning: str = Field(description="Brief reasoning for the classification")


class AgentPlan(BaseModel):
    steps: list[str] = Field(description="Steps to fulfill the request")
    tools_needed: list[str] = Field(description="Tools to use")
    expected_output: str = Field(description="Expected output format")


class ReflectionResult(BaseModel):
    is_sufficient: bool = Field(description="Whether retrieved context is sufficient")
    needs_clarification: bool = Field(default=False)
    clarification_question: Optional[str] = None
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in available context")


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    user_id: str
    chat_id: str
    project_id: Optional[str]
    intent: Optional[str]
    plan: Optional[str]
    retrieved_chunks: list[dict]
    needs_retrieval: bool
    needs_clarification: bool
    clarification_question: Optional[str]
    confidence_score: float
    citations: list[dict]
    iteration_count: int


class NeuraDeskAgent:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.rag = RAGPipeline(session)
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.3,
            api_key=settings.OPENAI_API_KEY or "sk-placeholder",
        )
        self.planner_llm = self.llm.with_structured_output(IntentAnalysis)
        self.plan_llm = self.llm.with_structured_output(AgentPlan)
        self.reflect_llm = self.llm.with_structured_output(ReflectionResult)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        graph.add_node("analyze_intent", self._analyze_intent)
        graph.add_node("create_plan", self._create_plan)
        graph.add_node("retrieve", self._retrieve)
        graph.add_node("reflect", self._reflect)
        graph.add_node("clarify", self._clarify)
        graph.add_node("generate", self._generate)

        graph.set_entry_point("analyze_intent")
        graph.add_edge("analyze_intent", "create_plan")
        graph.add_conditional_edges(
            "create_plan",
            self._route_after_plan,
            {"retrieve": "retrieve", "generate": "generate"},
        )
        graph.add_edge("retrieve", "reflect")
        graph.add_conditional_edges(
            "reflect",
            self._route_after_reflect,
            {
                "generate": "generate",
                "clarify": "clarify",
                "retrieve": "retrieve",
            },
        )
        graph.add_edge("clarify", END)
        graph.add_edge("generate", END)

        return graph.compile()

    async def _analyze_intent(self, state: AgentState) -> dict:
        last_message = state["messages"][-1].content
        analysis = await self.planner_llm.ainvoke([
            SystemMessage(content="Analyze the user's intent."),
            HumanMessage(content=last_message),
        ])
        return {
            "intent": analysis.intent,
            "needs_retrieval": analysis.needs_retrieval,
            "iteration_count": state.get("iteration_count", 0),
        }

    async def _create_plan(self, state: AgentState) -> dict:
        last_message = state["messages"][-1].content
        plan = await self.plan_llm.ainvoke([
            SystemMessage(content=f"Intent: {state.get('intent')}. Create an execution plan."),
            HumanMessage(content=last_message),
        ])
        return {"plan": "\n".join(f"{i+1}. {s}" for i, s in enumerate(plan.steps))}

    def _route_after_plan(self, state: AgentState) -> str:
        if state.get("needs_retrieval") or state.get("intent") in (
            "question", "summarize", "compare", "extract", "report", "explain", "search"
        ):
            return "retrieve"
        return "generate"

    async def _retrieve(self, state: AgentState) -> dict:
        last_message = state["messages"][-1].content
        chunks = await self.rag.search(
            query=last_message,
            user_id=state["user_id"],
            project_id=state.get("project_id"),
            top_k=settings.RETRIEVAL_TOP_K,
        )
        return {
            "retrieved_chunks": [
                {
                    "chunk_id": str(c.chunk_id),
                    "document_id": str(c.document_id),
                    "document_title": c.document_title,
                    "content": c.content,
                    "relevance_score": c.relevance_score,
                    "page_number": c.page_number,
                }
                for c in chunks
            ],
            "iteration_count": state.get("iteration_count", 0) + 1,
        }

    async def _reflect(self, state: AgentState) -> dict:
        context = self.rag.compress_context(
            [RetrievedChunk(**c) for c in state.get("retrieved_chunks", [])]
        )
        last_message = state["messages"][-1].content
        reflection = await self.reflect_llm.ainvoke([
            SystemMessage(content=f"Context:\n{context}\n\nEvaluate if this context is sufficient."),
            HumanMessage(content=last_message),
        ])
        return {
            "needs_clarification": reflection.needs_clarification,
            "clarification_question": reflection.clarification_question,
            "confidence_score": reflection.confidence,
        }

    def _route_after_reflect(self, state: AgentState) -> str:
        if state.get("needs_clarification"):
            return "clarify"
        if state.get("confidence_score", 0) < 0.3 and state.get("iteration_count", 0) < 3:
            return "retrieve"
        return "generate"

    async def _clarify(self, state: AgentState) -> dict:
        question = state.get("clarification_question", "Could you provide more details?")
        return {"messages": [AIMessage(content=question)]}

    async def _generate(self, state: AgentState) -> dict:
        chunks = state.get("retrieved_chunks", [])
        context = ""
        citations = []

        if chunks:
            retrieved = [RetrievedChunk(**c) for c in chunks]
            context = self.rag.compress_context(retrieved)
            citations = [
                {
                    "document_id": c["document_id"],
                    "chunk_id": c["chunk_id"],
                    "relevance_score": c["relevance_score"],
                    "excerpt": c["content"][:200],
                    "document_title": c["document_title"],
                }
                for c in chunks[:5]
            ]

        confidence = state.get("confidence_score", 0.7 if context else 0.5)

        messages = [SystemMessage(content=SYSTEM_PROMPT)]
        if context:
            messages.append(SystemMessage(content=f"Context from documents:\n\n{context}"))
        messages.extend(state["messages"])

        response = await self.llm.ainvoke(messages)
        content = response.content

        if confidence < 0.5:
            content = (
                "*Note: I have moderate confidence in this response. "
                "Please verify against your source documents.*\n\n" + content
            )

        return {
            "messages": [AIMessage(content=content)],
            "citations": citations,
            "confidence_score": confidence,
        }

    async def run(
        self,
        message: str,
        user_id: str,
        chat_id: str,
        project_id: Optional[str] = None,
        history: Optional[list[BaseMessage]] = None,
    ) -> dict:
        initial_state: AgentState = {
            "messages": (history or []) + [HumanMessage(content=message)],
            "user_id": user_id,
            "chat_id": chat_id,
            "project_id": project_id,
            "intent": None,
            "plan": None,
            "retrieved_chunks": [],
            "needs_retrieval": False,
            "needs_clarification": False,
            "clarification_question": None,
            "confidence_score": 0.0,
            "citations": [],
            "iteration_count": 0,
        }

        result = await self.graph.ainvoke(initial_state)
        last_ai = result["messages"][-1]

        return {
            "content": last_ai.content,
            "confidence_score": result.get("confidence_score", 0.0),
            "citations": result.get("citations", []),
            "intent": result.get("intent"),
            "plan": result.get("plan"),
        }
