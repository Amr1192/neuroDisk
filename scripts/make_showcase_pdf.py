"""Generate a one/two-page project showcase PDF for NeuraDesk.

Run: python scripts/make_showcase_pdf.py
Output: NeuraDesk_Showcase.pdf in the repo root.
"""
from pathlib import Path
from fpdf import FPDF

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
TITLE = "NeuraDesk"
SUBTITLE = "Your intelligent second brain for documents, research, and productivity."

DESCRIPTION = (
    "NeuraDesk is a production-grade, AI-integrated research workspace (SaaS). It unifies "
    "document intelligence, a retrieval-augmented generation (RAG) pipeline, and a multi-step "
    "agentic AI workflow into a single platform. Users upload documents (PDF, DOCX, PPT, CSV, "
    "Markdown, URLs); NeuraDesk parses, chunks, embeds, and semantically searches them, then a "
    "LangGraph agent plans, retrieves, reflects, and answers with grounded source citations, "
    "confidence scores, and anti-hallucination guardrails."
)

AI_HIGHLIGHTS = [
    ("RAG Pipeline", "Parse -> chunk -> embed (text-embedding-3-small) -> pgvector semantic search -> grounded generation with citations."),
    ("Agentic AI", "LangGraph multi-step agent: planning, retrieval, reflection, and tool calling (not just a chatbot)."),
    ("Grounded Chat", "Source citations, confidence scores, and 'prefer I-don't-know over fabrication' guardrails."),
    ("Enterprise-Ready", "JWT + refresh tokens, RBAC, rate limiting, audit logs, admin dashboard, and analytics."),
]

TECH_STACK = [
    ("Frontend", "Next.js 15, React 19, TypeScript, Tailwind CSS, shadcn/ui, Framer Motion"),
    ("Backend", "FastAPI, Python 3.12, SQLAlchemy 2.0, Alembic, Pydantic"),
    ("AI", "LangGraph, LangChain, OpenAI GPT-4o, text-embedding-3-small"),
    ("Data", "PostgreSQL 16 + pgvector, Redis"),
    ("DevOps", "Docker, Docker Compose, Nginx, GitHub Actions"),
]

LINKS = [
    ("GitHub Repository", "https://github.com/Abd-El-RahmanAziz4869/Neuradesk"),
    ("Documentation", "https://github.com/Abd-El-RahmanAziz4869/Neuradesk/tree/main/docs"),
    ("API Reference (interactive)", "http://localhost:8000/api/docs  (when running locally)"),
]

# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
INK = (23, 23, 33)
ACCENT = (99, 91, 255)
MUTED = (110, 110, 125)
LINE = (222, 222, 232)


class PDF(FPDF):
    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 10, "NeuraDesk - AI-Integrated Project Showcase", align="C")


def sanitize(text: str) -> str:
    # fpdf core fonts use latin-1; replace common unicode punctuation.
    repl = {
        "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
        "\u2013": "-", "\u2014": "-", "\u2192": "->", "\u2705": "[x]",
        "\u2022": "-", "\u00a0": " ",
    }
    for k, v in repl.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def section(pdf: PDF, label: str):
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*ACCENT)
    pdf.cell(0, 8, sanitize(label), new_x="LMARGIN", new_y="NEXT")
    y = pdf.get_y()
    pdf.set_draw_color(*LINE)
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.ln(2)


def build() -> Path:
    pdf = PDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 18, 18)
    pdf.add_page()

    # Title band
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(*INK)
    pdf.cell(0, 14, sanitize(TITLE), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 12)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(0, 6, sanitize(SUBTITLE))
    pdf.ln(1)
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.8)
    y = pdf.get_y()
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.set_line_width(0.2)

    # Description
    section(pdf, "Project Description")
    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(*INK)
    pdf.multi_cell(0, 5.5, sanitize(DESCRIPTION))

    # AI highlights
    section(pdf, "AI Integration Highlights")
    for name, desc in AI_HIGHLIGHTS:
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(*ACCENT)
        pdf.cell(38, 6, sanitize(name), new_x="RIGHT", new_y="TOP")
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(*INK)
        pdf.set_x(pdf.l_margin + 40)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 40, 5.5, sanitize(desc))
        pdf.ln(0.5)

    # Tech stack
    section(pdf, "Tech Stack")
    for layer, tech in TECH_STACK:
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(*ACCENT)
        pdf.cell(28, 6, sanitize(layer), new_x="RIGHT", new_y="TOP")
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(*INK)
        pdf.set_x(pdf.l_margin + 30)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 30, 5.5, sanitize(tech))
        pdf.ln(0.5)

    # Links
    section(pdf, "Relevant Links")
    for label, url in LINKS:
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(*INK)
        pdf.cell(0, 6, sanitize(label + ":"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        is_http = url.startswith("http")
        pdf.set_text_color(*(ACCENT if is_http else MUTED))
        link = url if is_http and " " not in url else None
        pdf.cell(0, 6, sanitize("   " + url), new_x="LMARGIN", new_y="NEXT",
                 link=link)
        pdf.ln(1)

    out = Path(__file__).resolve().parents[1] / "NeuraDesk_Showcase.pdf"
    pdf.output(str(out))
    return out


if __name__ == "__main__":
    path = build()
    print(f"Wrote {path}")
